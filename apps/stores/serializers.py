from rest_framework import serializers
from apps.stores.models import Store, Inventory
from apps.products.models import Product

class InventorySerializer(serializers.ModelSerializer):
    """
    Serializer for representing a store's stock of a specific product.
    Used as a nested serializer within StoreSerializer.
    """
    product_title = serializers.CharField(source='product.title', read_only=True)
    product_id = serializers.IntegerField(source='product.id', read_only=True)

    class Meta:
        model = Inventory
        fields = ('product_id', 'product_title', 'quantity')
        read_only_fields = fields

class StoreSerializer(serializers.ModelSerializer):
    """
    Serializer for listing and retrieving a single store.
    When retrieving a single store, it includes its inventory details.
    """
    # Includes related inventory items when retrieving a single store detail
    inventory_items = InventorySerializer(many=True, read_only=True) 

    class Meta:
        model = Store
        fields = ('id', 'name', 'location', 'inventory_items')


class InventoryListingSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2, read_only=True
    )
    category_name = serializers.CharField(
        source="product.category.name", read_only=True
    )

    class Meta:
        model = Inventory
        fields = ("product_title", "product_price", "category_name", "quantity")