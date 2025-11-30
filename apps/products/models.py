from django.db import models
from django.utils import timezone
# Create your models here.


class Category(models.Model):
    """
    Defines product categories.
    """
    name = models.CharField(max_length=255, unique=True) 

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

class Product(models.Model):
    """
    Core product definition.
    """
    title = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True) # optional field
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='products'
    )

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title