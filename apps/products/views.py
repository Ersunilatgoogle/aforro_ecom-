from rest_framework.views import APIView # Now using the base APIView
from rest_framework.response import Response # Needed for manual response generation
from rest_framework.throttling import AnonRateThrottle
from django.shortcuts import get_object_or_404 
from django.db.models import Prefetch, Q
from rest_framework import status
from django.core.cache import cache
from django.conf import settings
import logging
from django.db.models import Case, When
from .models import Product
from .serializers import ProductSerializer, ProductTitleSerializer, ProductSearchSerializer
from apps.stores.models import Inventory
from django.db.models.functions import Coalesce
from django.db.models import Count, F, Q, Subquery, OuterRef, Value, IntegerField
from rest_framework.pagination import PageNumberPagination

# Import render is unused, removed for cleanup
# from django.shortcuts import render # Removed as it's not used in an API context


logger = logging.getLogger(__name__)
SUGGESTION_CACHE_PREFIX = "product_suggest:"
SUGGESTION_TTL_SECONDS = 60  # adjust as needed

# --- Custom Throttling Class (P2.2: Rate Limiting) ---
class TwentyPerMinuteThrottle(AnonRateThrottle):
    """
    Limits anonymous requests to 20 per minute.
    This class uses the 'anon' rate defined in the REST_FRAMEWORK settings.
    """
    scope = 'anon'


# --- Search and Suggestion View (GET /api/search/suggest/) ---
class ProductSuggestionView(APIView):
    """
    Provides product suggestions based on a query string in the 'q' parameter.
    
    Rules Implemented:
    1. Minimum 3 characters required.
    2. Return up to 10 product titles.
    3. Prefix matches appear before general matches.
    4. Rate limited to 20 requests per minute per IP.
    """
    # The user's provided throttle class name
    throttle_classes = [TwentyPerMinuteThrottle] 
    
    def get_queryset(self, query):
        """
        Helper method to fetch the filtered and prioritized queryset.
        Implements the rule: Prefix matches appear before general matches.
        """
        # 1. Look for products that START with the query (Prefix Match)
        # Prioritize results that start with the query string
        prefix_matches = Product.objects.filter(title__istartswith=query)
        
        # 2. Look for products that CONTAIN the query but DO NOT start with it (General Match)
        # Exclude those already found in prefix_matches
        general_matches = Product.objects.filter(
            title__icontains=query
        ).exclude(
            title__istartswith=query
        )
        
        # 3. Combine results, prioritizing prefix matches
        # Convert to list to combine querysets before slicing
        return list(prefix_matches) + list(general_matches)


    def get(self, request, *args, **kwargs):
        """Handles the GET request for search suggestions, enforcing all rules."""
        # Retrieve the search query parameter 'q'
        query = request.query_params.get('q', '')
        
        # Rule Check 1: Minimum 3 characters required
        if len(query) < 3:
            return Response(
                {"detail": "Query parameter 'q' must be at least 3 characters long."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cache_key = f"{SUGGESTION_CACHE_PREFIX}{query.lower()}"

        cached = cache.get(cache_key)
        if cached is not None:
            logger.info("PRODUCT SUGGEST: cache hit for %s", query)
            return Response(cached)

        logger.info("PRODUCT SUGGEST: cache miss for %s", query)
        queryset = self.get_queryset(query)

        # Rule Check 3: Prefix prioritization (done in get_queryset)
        queryset = self.get_queryset(query)
        
        # Rule Check 2: Manually serialize only the first 10 items to enforce the limit
        serializer = ProductTitleSerializer(queryset[:10], many=True) 
        
        cache.set(cache_key, serializer.data, timeout=SUGGESTION_TTL_SECONDS)

        # Return the response
        return Response(serializer.data)

# --- Standard Product Views (Unchanged) ---

class ProductListAPIView(APIView):
    """
    Lists all products.
    GET /api/products/
    """
    def get(self, request):
        queryset = Product.objects.all()
        # Manually serialize the data (many=True is crucial for a list)
        serializer = ProductSerializer(queryset, many=True)
        return Response(serializer.data)

class ProductDetailAPIView(APIView):
    """
    Retrieves a single product by ID.
    GET /api/products/<int:pk>/
    """
    def get(self, request, pk):
        # Manually retrieve the object, raising a 404 if not found
        product = get_object_or_404(Product, pk=pk)
        
        # Manually serialize the data
        serializer = ProductSerializer(product)
        return Response(serializer.data)



class ProductSearchPagination(PageNumberPagination):
    page_size_query_param = "page_size"
    max_page_size = 50


class ProductSearchView(APIView):
    pagination_class = ProductSearchPagination

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        min_price = request.query_params.get("min_price")
        max_price = request.query_params.get("max_price")
        category = request.query_params.get("category")
        store_id = request.query_params.get("store_id")
        sort = request.query_params.get("sort")
        in_stock = request.query_params.get("in_stock")

        queryset = Product.objects.select_related("category")

        if q:
            queryset = queryset.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(category__name__icontains=q)
            )

        if category:
            queryset = queryset.filter(category_id=category)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        if store_id:
            inventory = Inventory.objects.filter(
                store_id=store_id, product_id=OuterRef("pk")
            ).values("quantity")[:1]
            queryset = queryset.annotate(
                inventory_quantity=Coalesce(
                    Subquery(inventory), Value(0), output_field=IntegerField()
                )
            )
            if in_stock == "true":
                queryset = queryset.filter(inventory_quantity__gt=0)
        elif in_stock == "true":
            queryset = queryset.filter(inventory__quantity__gt=0).distinct()

        if sort == "price":
            queryset = queryset.order_by("price")
        elif sort == "newest":
            queryset = queryset.order_by("-created_at")
        elif sort == "relevance" and q:
            queryset = queryset.order_by(
                Case(
                    When(title__istartswith=q, then=Value(0)),
                    default=Value(1),
                    output_field=IntegerField(),
                ),
                "-created_at",
            )
        else:
            queryset = queryset.order_by("-created_at")

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request)
        serializer = ProductSearchSerializer(page or queryset, many=True)

        if page is not None:
            return paginator.get_paginated_response(serializer.data)

        return Response(serializer.data)