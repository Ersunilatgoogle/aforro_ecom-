from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from apps.products.models import Category, Product
from apps.stores.models import Store, Inventory

class InventoryListingTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Books")
        self.store = Store.objects.create(name="Shelf Store", location="Shelf City")
        self.product_a = Product.objects.create(title="A Tale", price=12, category=self.category)
        self.product_z = Product.objects.create(title="Z Story", price=20, category=self.category)
        Inventory.objects.create(store=self.store, product=self.product_z, quantity=4)
        Inventory.objects.create(store=self.store, product=self.product_a, quantity=2)

    def test_inventory_sorted_by_product_title(self):
        url = reverse("store-inventory", kwargs={"store_id": self.store.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        titles = [item["product_title"] for item in response.data]
        self.assertEqual(titles, sorted(titles))
        self.assertEqual(response.data[0]["product_title"], "A Tale")
        self.assertEqual(response.data[1]["product_title"], "Z Story")