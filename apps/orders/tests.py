from django.test import TestCase

# Create your tests here.

from django.urls import reverse
from rest_framework import status
from apps.products.models import Category, Product
from apps.stores.models import Store, Inventory

class OrderWorkflowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Electronics")
        self.store = Store.objects.create(name="Test Store", location="City")
        self.product = Product.objects.create(
            title="Laptop",
            price=1000,
            description="Test laptop",
            category=self.category,
        )
        Inventory.objects.create(store=self.store, product=self.product, quantity=10)

    def test_order_confirmed_when_stock_available(self):
        payload = {
            "store_id": self.store.id,
            "items": [{"product_id": self.product.id, "quantity_requested": 2}],
        }
        response = self.client.post(reverse("order-create"), data=payload, content_type="application/json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "CONFIRMED")
        self.product.refresh_from_db()
        self.assertEqual(Inventory.objects.get(store=self.store, product=self.product).quantity, 8)

    def test_order_rejected_when_stock_missing(self):
        payload = {
            "store_id": self.store.id,
            "items": [{"product_id": self.product.id, "quantity_requested": 20}],
        }
        response = self.client.post(reverse("order-create"), data=payload, content_type="application/json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "REJECTED")
        self.assertEqual(Inventory.objects.get(store=self.store, product=self.product).quantity, 10)