from django.apps import AppConfig
from django.core.cache import cache

SUGGESTION_CACHE_PREFIX = "product_suggest:"  # move the constant here (or to a shared module)

def clear_suggestion_cache(**kwargs):
    keys = cache.keys(f"{SUGGESTION_CACHE_PREFIX}*")
    if keys:
        cache.delete_many(keys)

class ProductsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.products"
    label = "products"

    def ready(self):
        from django.db.models.signals import post_save, post_delete
        from .models import Product

        post_save.connect(clear_suggestion_cache, sender=Product, dispatch_uid="product_save_clear_cache")
        post_delete.connect(clear_suggestion_cache, sender=Product, dispatch_uid="product_delete_clear_cache")