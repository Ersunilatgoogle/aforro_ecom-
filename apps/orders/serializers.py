from rest_framework import serializers
from apps.products.models import Product
from apps.orders.models import Order, OrderItem
from apps.stores.models import Store 

# --- Nested Serializers for Input/Output ---

class OrderItemInputSerializer(serializers.Serializer):
    """
    Handles the validation for each item within the 'items' list 
    when receiving the order creation request.
    """
    product_id = serializers.IntegerField()
    quantity_requested = serializers.IntegerField(min_value=1)

class OrderItemOutputSerializer(serializers.ModelSerializer):
    """
    Handles the representation of OrderItem for output responses (listing or creation confirmation).
    """
    # Expose the product title and ID directly from the related product object
    product_title = serializers.CharField(source='product.title', read_only=True)
    product_id = serializers.IntegerField(source='product.id', read_only=True)

    class Meta:
        model = OrderItem
        fields = ('product_id', 'product_title', 'quantity_requested')
        read_only_fields = fields


# --- Main Serializers ---

class OrderCreationInputSerializer(serializers.Serializer):
    """
    Serializer for validating the POST request data to /api/orders/.
    It validates the store ID and the list of requested items.
    """
    
    store_id = serializers.IntegerField(help_text="The ID of the store fulfilling the order.")
    items = OrderItemInputSerializer(many=True, help_text="List of products and quantities requested.")

    def validate_store_id(self, value):
        """Custom validation to ensure the store exists."""
        if not Store.objects.filter(id=value).exists():
            raise serializers.ValidationError(f"Store with ID '{value}' not found.")
        return value

class OrderCreationOutputSerializer(serializers.ModelSerializer):
    """
    Serializer used to format the final Order response after creation.
    """
    store_name = serializers.CharField(source='store.name', read_only=True)
    items = OrderItemOutputSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'store_id', 'store_name', 'status', 'created_at', 'items')
        read_only_fields = ('id', 'store_id', 'store_name', 'status', 'created_at', 'items')

class OrderListingSerializer(OrderCreationOutputSerializer):
    """
    Serializer for the GET /api/stores/<store_id>/orders/ endpoint.
    It inherits the structure from OrderCreationOutputSerializer for consistency.
    It is intentionally left empty (using 'pass') because it requires no 
    additional fields or methods beyond what the base class provides.
    """
    pass