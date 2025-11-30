import time
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from apps.orders.models import Order 

@shared_task
def send_order_confirmation_email(order_id):
    """
    Sends an order confirmation or rejection email asynchronously using Django's SMTP backend.
    The recipients are read from the ORDER_EMAIL_TO setting (comma-separated list).
    """
    try:
        # Check if running synchronously (eager mode) during debug
        is_eager = getattr(settings, 'CELERY_TASK_ALWAYS_EAGER', False)
        
        # Fetch the order object
        order = Order.objects.get(id=order_id)
        
        # --- START Task Execution ---
        print(f"--- CELERY TASK START: Processing Order {order_id} (EAGER: {is_eager}) ---")
        
        if not is_eager:
            # Simulate network delay only if running in a real worker
            time.sleep(5) 
        
        # Determine email content based on final order status
        if order.status == Order.STATUS_CONFIRMED:
            subject = f"Order #{order.id}: Confirmed and Processing"
            message_body = (
                f"Your order (ID: {order.id}) from {order.store.name} has been confirmed. "
                f"We are now processing {order.items.all().count()} items. "
                f"Thank you for your business!"
            )
            print(f"[SUCCESS] Confirmation email prepared for CONFIRMED Order ID: {order.id}")
        
        elif order.status == Order.STATUS_REJECTED:
            subject = f"Order #{order.id}: Stock Unavailable (Rejected)"
            message_body = (
                f"We regret to inform you that your order (ID: {order.id}) from {order.store.name} "
                f"has been rejected due to insufficient stock for one or more items. "
                f"No charges have been made."
            )
            print(f"[NOTE] Rejection notification prepared for REJECTED Order ID: {order.id}")
            
        else:
            subject = f"Order #{order.id}: Status Update ({order.status})"
            message_body = f"Your order is currently in status: {order.status}."
            print(f"[WARNING] Order ID {order.id} has an unexpected status: {order.status}")

        
        # --- 2. Prepare Recipients from Environment Variable (FIXED) ---
        
        # Retrieve the comma-separated string from the environment variable
        # Note: We must use the string setting (ORDER_EMAIL_TO) and parse it.
        recipient_string = getattr(settings, 'ORDER_EMAIL_TO', '')
        
        # Split the string, strip whitespace, and filter out any empty entries
        # This correctly converts "a@a.com, b@b.com" into ['a@a.com', 'b@b.com']
        recipient_list = [email.strip() for email in recipient_string.split(',') if email.strip()]

        from_email = settings.DEFAULT_FROM_EMAIL
        
        if not recipient_list:
            print("[FATAL ERROR] ORDER_EMAIL_TO setting is empty. Cannot send email.")
            return

        # --- 3. Send the Email ---
        # sent_count = send_mail(
        #     subject=subject,
        #     message=message_body,
        #     from_email=from_email,
        #     recipient_list=recipient_list, # <--- Now uses the parsed list of recipients
        #     fail_silently=False, 
        # )

        try:
            print(f"[MAIL] backend={settings.EMAIL_BACKEND}")
            print(f"[MAIL] from={from_email}")
            print(f"[MAIL] to={recipient_list}")

            sent_count = send_mail(
                subject=subject,
                message=message_body,
                from_email=from_email,
                recipient_list=recipient_list,
                fail_silently=False,
            )
            print(f"[MAIL] sent_count={sent_count}")
            print(f"--- CELERY TASK END: {sent_count} real email(s) sent for Order {order.id} to {', '.join(recipient_list)} ---")
            print(f"--- CELERY TASK END: Order {order.id} Processed ---")
        except Exception as mail_err:
            print(f"[MAIL][ERROR] {mail_err}")
            return

        # print(f"--- CELERY TASK END: {sent_count} real email(s) sent for Order {order.id} to {', '.join(recipient_list)} ---")
        # print(f"--- CELERY TASK END: Order {order.id} Processed ---")


    except Order.DoesNotExist:
        print(f"[ERROR] Order with ID {order_id} not found.")
    except Exception as e:
        # This will catch connection/authentication errors from the SMTP server
        print(f"[FATAL ERROR] Failed to process order confirmation for {order_id}: {e}")