from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from apps.products.models import Category, Product
from apps.stores.models import Store, Inventory

class ProductSearchTests(TestCase):
    def setUp(self):
        cat = Category.objects.create(name="Gadgets")
        self.store = Store.objects.create(name="Main Store", location="City")
        self.product = Product.objects.create(title="Phone", price=300, category=cat)
        Inventory.objects.create(store=self.store, product=self.product, quantity=5)

    def test_product_search_filters_and_inventory_annotation(self):
        url = reverse("product-search")
        response = self.client.get(
            f"{url}?q=phone&store_id={self.store.id}&page=1&page_size=10"
        )
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.data["count"], 1)

        results = response.data["results"]
        phone_row = next(r for r in results if r["title"] == "Phone")
        self.assertEqual(phone_row["inventory_quantity"], 5)