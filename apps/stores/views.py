from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework import status

# Import models and serializers
from apps.stores.models import Store, Inventory
from apps.orders.models import Order
from apps.orders.serializers import OrderListingSerializer 
from .serializers import StoreSerializer, InventoryListingSerializer

# --- Order Listing within Store context (P2.4) ---
class OrderListByStoreAPIView(APIView):
    """
    Lists all orders associated with a specific store.
    GET /api/stores/<uuid:store_id>/orders/
    """
    def get(self, request, store_id):
        # 1. Ensure the Store exists (404 handled by get_object_or_404)
        store = get_object_or_404(Store, pk=store_id)
        
        # 2. Filter Orders for that store
        # Prefetch related OrderItems and their Products to solve N+1 queries
        queryset = store.orders.all().prefetch_related('items__product')

        # 3. Serialize the data
        serializer = OrderListingSerializer(queryset, many=True)
        
        return Response(serializer.data)

# --- Basic Store CRUD Views ---

class StoreListAPIView(APIView):
    """
    Lists all stores.
    GET /api/stores/
    """
    def get(self, request):
        queryset = Store.objects.all()
        serializer = StoreSerializer(queryset, many=True)
        return Response(serializer.data)

class StoreDetailAPIView(APIView):
    """
    Retrieves a single store by ID, including its inventory.
    GET /api/stores/<uuid:pk>/
    """
    def get(self, request, pk):
        # Prefetch related inventory items for efficiency
        queryset = Store.objects.prefetch_related('inventory_items__product')
        store = get_object_or_404(queryset, pk=pk)
        
        serializer = StoreSerializer(store)
        return Response(serializer.data)



class StoreInventoryAPIView(APIView):
    def get(self, request, store_id):
        store = get_object_or_404(Store, pk=store_id)
        queryset = (
            Inventory.objects.filter(store=store)
            .select_related("product__category")
            .order_by("product__title")
        )
        serializer = InventoryListingSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)