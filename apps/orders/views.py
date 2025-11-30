from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from django.shortcuts import get_object_or_404
from .models import Order, OrderItem 
from .serializers import (
    OrderCreationInputSerializer,
    OrderCreationOutputSerializer,
    OrderListingSerializer
)
from apps.products.models import Product 
from apps.stores.models import Store, Inventory
from .tasks import send_order_confirmation_email

class OrderCreationView(APIView):
    """
    Handles the creation of a new order, managing inventory deduction 
    transactionally, and triggering an asynchronous email task for confirmation/rejection.
    """
    def post(self, request):
        input_serializer = OrderCreationInputSerializer(data=request.data)
        if not input_serializer.is_valid():
            return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = input_serializer.validated_data
        store_id = data['store_id']
        requested_items = data['items']
        
        # Ensure the store exists
        store = get_object_or_404(Store, id=store_id)
        order = None

        try:
            with transaction.atomic():
                # Step 1: Check inventory and lock rows
                inventory_locks = Inventory.objects.select_for_update().filter(
                    store=store_id,
                    product_id__in=[item['product_id'] for item in requested_items]
                ).select_related('product')
                
                inventory_map = {inv.product_id: inv for inv in inventory_locks}
                
                # Check if all items are in stock
                all_in_stock = True
                for item in requested_items:
                    product_id = item['product_id']
                    quantity_requested = item['quantity_requested']
                    
                    if (product_id not in inventory_map or 
                        inventory_map[product_id].quantity < quantity_requested):
                        all_in_stock = False
                        break
                
                # Set order status based on inventory check
                order_status = Order.STATUS_CONFIRMED if all_in_stock else Order.STATUS_REJECTED
                
                # Create the order
                order = Order.objects.create(
                    store=store,
                    status=order_status
                )
                
                # Process items
                order_items = []
                for item in requested_items:
                    product_id = item['product_id']
                    quantity_requested = item['quantity_requested']
                    product = get_object_or_404(Product, id=product_id)
                    
                    # Deduct stock if order is confirmed
                    if order_status == Order.STATUS_CONFIRMED:
                        inventory = inventory_map[product_id]
                        inventory.quantity -= quantity_requested
                        inventory.save()
                    
                    # Create order item
                    order_items.append(OrderItem(
                        order=order,
                        product=product,
                        quantity_requested=quantity_requested
                    ))
                
                OrderItem.objects.bulk_create(order_items)
                
                # Trigger email after successful commit
                transaction.on_commit(lambda: send_order_confirmation_email.delay(order.id))
                
        except Exception as e:
            return Response(
                {"detail": f"An error occurred: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Return the created order
        order.refresh_from_db()  # Ensure we have the latest data
        output_serializer = OrderCreationOutputSerializer(order)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

class OrderListingView(generics.ListAPIView):
    """
    Returns a list of all orders for a specific store ID.
    """
    serializer_class = OrderListingSerializer

    def get_queryset(self):
        store_id = self.kwargs.get('store_id')
        
        # Ensure the store exists
        get_object_or_404(Store, id=store_id)

        # Retrieve all orders for the store, prefetching related items and product details
        queryset = Order.objects.filter(store_id=store_id).prefetch_related(
            'items__product'
        ).order_by('-created_at')
        
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)