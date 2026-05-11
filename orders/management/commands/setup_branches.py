from django.core.management.base import BaseCommand
from orders.models import Branch, PaperType
from datetime import time


class Command(BaseCommand):
    help = 'Setup initial data'

    def handle(self, *args, **options):
        self.stdout.write('Setting up branches...')

        # Create branches
        branches_data = [
            ('Downtown Branch', '123 MG Road, Bengaluru', '+91 9876543210', 'downtown@photocopypro.com'),
            ('North Branch', '456 Sector 62, Noida', '+91 9876543211', 'north@photocopypro.com'),
            ('South Branch', '789 Anna Salai, Chennai', '+91 9876543212', 'south@photocopypro.com'),
        ]

        for name, address, phone, email in branches_data:
            branch, created = Branch.objects.get_or_create(
                name=name,
                defaults={
                    'address': address,
                    'location': 'https://maps.google.com',
                    'contact_number': phone,
                    'email': email,
                    'opening_time': time(9, 0),
                    'closing_time': time(21, 0),
                    'is_active': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created: {name}'))

        # Create paper types
        paper_data = [
            ('A4', 'STANDARD', 1.0),
            ('A3', 'STANDARD', 1.5),
            ('LEGAL', 'STANDARD', 1.3),
            ('PHOTO', 'PHOTO_QUALITY', 2.5),
        ]

        for name, quality, multiplier in paper_data:
            paper, created = PaperType.objects.get_or_create(
                name=name,
                quality=quality,
                defaults={'price_multiplier': multiplier, 'is_available': True}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created paper: {name}'))

        self.stdout.write(self.style.SUCCESS('\n✅ Setup complete!'))