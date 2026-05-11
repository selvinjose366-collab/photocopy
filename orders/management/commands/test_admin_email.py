from django.core.management.base import BaseCommand
from django.conf import settings
from orders.utils import send_admin_new_order_notification


class Command(BaseCommand):
    help = 'Test admin email notification'

    def handle(self, *args, **options):
        from orders.models import Order

        # Get the most recent order or create a test one
        order = Order.objects.first()

        if order:
            self.stdout.write(f"Sending test admin notification for order {order.order_id}...")
            if send_admin_new_order_notification(order):
                self.stdout.write(self.style.SUCCESS(f"✓ Test email sent to {settings.ADMIN_EMAIL}"))
            else:
                self.stdout.write(self.style.ERROR("✗ Failed to send test email"))
        else:
            self.stdout.write(self.style.ERROR("No orders found. Please create an order first."))