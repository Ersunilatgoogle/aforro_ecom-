from django.apps import AppConfig


class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'   # Using BigAutoField for default integer PK
    name = 'apps.orders'
    label = 'orders'
