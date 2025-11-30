from celery import shared_task
from django.core.mail import send_mail
from apps.stores.models import Store, Inventory
from django.conf import settings


LOW_STOCK_THRESHOLD = 20  # adjust as needed

@shared_task
def generate_daily_inventory_summary():
    lines = []
    for store in Store.objects.all():
        low = (
            Inventory.objects
            .select_related("product", "store")
            .filter(store=store, quantity__lt=LOW_STOCK_THRESHOLD)
            .order_by("product__title")[:100]  # cap to avoid huge emails
        )
        if low:
            lines.append(f"Store: {store.name} ({store.location})")
            for inv in low:
                lines.append(f"  - {inv.product.title}: qty={inv.quantity}")
            lines.append("")

    body = "\n".join(lines) or "All stores are healthy. No low stock items today."
    send_mail(
        "Daily Inventory Summary",
        body,
        settings.DEFAULT_FROM_EMAIL,
        settings.OPS_EMAIL_TO,
    )
    return f"Summary generated."