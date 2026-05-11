from django.core.management.base import BaseCommand
from django.utils import timezone
from orders.models import Order
from orders.utils import send_order_ready_email


class Command(BaseCommand):
    help = 'Send ready notifications to customers with READY status'

    def add_arguments(self, parser):
        parser.add_argument(
            '--order-id',
            type=str,
            help='Send notification for specific order ID'
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Send notifications to all ready orders'
        )

    def handle(self, *args, **options):
        if options['order_id']:
            # Send for specific order
            try:
                order = Order.objects.get(order_id=options['order_id'])
                if order.status == 'READY' and not order.ready_notification_sent:
                    if send_order_ready_email(order):
                        order.ready_notification_sent = True
                        order.ready_notification_sent_at = timezone.now()
                        order.save()
                        self.stdout.write(self.style.SUCCESS(f'✓ Notification sent to {order.customer_email}'))
                    else:
                        self.stdout.write(self.style.ERROR(f'✗ Failed to send notification'))
                else:
                    self.stdout.write(self.style.WARNING('Order is not ready or notification already sent'))
            except Order.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Order {options["order_id"]} not found'))

        elif options['all']:
            # Send to all ready orders
            ready_orders = Order.objects.filter(status='READY', ready_notification_sent=False)
            count = ready_orders.count()

            if count == 0:
                self.stdout.write(self.style.WARNING('No pending ready notifications found'))
                return

            self.stdout.write(f'Found {count} orders pending notification...')

            sent = 0
            for order in ready_orders:
                if send_order_ready_email(order):
                    order.ready_notification_sent = True
                    order.ready_notification_sent_at = timezone.now()
                    order.save()
                    sent += 1
                    self.stdout.write(f'  ✓ Sent to {order.customer_email} ({order.order_id})')

            self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully sent {sent} out of {count} notifications'))

        else:
            self.stdout.write(self.style.ERROR('Please specify --order-id or --all'))