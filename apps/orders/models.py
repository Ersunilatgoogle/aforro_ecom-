from django.db import models

# Create your models here.


# Import models using the relative app path
from apps.stores.models import Store
from apps.products.models import Product

class Order(models.Model):
    """
    Represents a customer order.
    """
    # Required Status Choices
    STATUS_PENDING = 'PENDING'
    STATUS_CONFIRMED = 'CONFIRMED'
    STATUS_REJECTED = 'REJECTED'
    
    STATUS_CHOICES = (
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_REJECTED, 'Rejected'),
    )

    store = models.ForeignKey(
        Store, 
        on_delete=models.PROTECT, 
        related_name='orders',
        help_text="The store fulfilling this order."
    )
    status = models.CharField(
        max_length=10, 
        choices=STATUS_CHOICES, 
        default=STATUS_PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at'] # Newest orders first

    def __str__(self):
        return f"Order {self.id} ({self.status}) at {self.store.name}"

class OrderItem(models.Model):
    """
    Represents a single item within an order.
    """
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity_requested = models.PositiveIntegerField()

    class Meta:
        # Ensures a product appears only once per order
        unique_together = ('order', 'product') 

    def __str__(self):
        return f"{self.quantity_requested} x {self.product.title}"