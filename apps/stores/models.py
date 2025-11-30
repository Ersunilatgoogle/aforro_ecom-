from django.db import models

# Create your models here.


# Import Product using the relative app path
from apps.products.models import Product 

class Store(models.Model):
    """
    Defines a physical store location.
    """
    name = models.CharField(max_length=255, unique=True)
    location = models.CharField(max_length=255)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class Inventory(models.Model):
    """
    Tracks the stock level of a specific product at a specific store.
    """
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='inventory_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory_entries')
    quantity = models.PositiveIntegerField(default=0)

    class Meta:
        # CRUCIAL CONSTRAINT: A store must have at most one inventory row per product.
        unique_together = ('store', 'product') 
        verbose_name_plural = "Inventory"

    def __str__(self):
        return f"{self.product.title} in {self.store.name}: {self.quantity}"