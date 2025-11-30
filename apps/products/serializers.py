from rest_framework import serializers

# --- ABSOLUTE IMPORTS ---
# Using absolute imports for robust cross-app dependency resolution.
from apps.products.models import Category, Product
from apps.stores.models import Store, Inventory 

# --- 1. Basic Product Serializer for Search/Nested use (P2.1 Requirement) ---
class ProductTitleSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer used specifically for search suggestions (GET /api/search/suggest/).
    Only exposes the ID and Title for quick, concise results.
    """
    class Meta:
        model = Product
        fields = ('id', 'title')

# --- 2. Product Detail Serializer (Existing/Standard) ---
class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = ('id', 'title', 'price', 'description', 'category', 'category_name')
        read_only_fields = ('id', 'category_name')

# --- 3. Inventory Serializer (Existing/Standard) ---
class InventorySerializer(serializers.ModelSerializer):
    """
    Serializer for the Inventory model, including nested product details
    and the derived store name.
    """
    # Uses the ProductSerializer for nesting product details
    product = ProductSerializer(read_only=True)
    store_name = serializers.CharField(source='store.name', read_only=True)

    class Meta:
        model = Inventory
        # Fields completed: includes ID, nested product details, quantity, and store name.
        fields = ('id', 'product', 'quantity', 'store_name')
        read_only_fields = ('id', 'product', 'store_name')




class ProductSearchSerializer(serializers.ModelSerializer):
    inventory_quantity = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "title", "description", "price", "created_at",
            "category", "inventory_quantity",
        ]