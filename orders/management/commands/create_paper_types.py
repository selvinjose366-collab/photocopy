from django.core.management.base import BaseCommand
from orders.models import PaperType


class Command(BaseCommand):
    help = 'Create default paper types'

    def handle(self, *args, **options):
        paper_types = [
            ('A4', 'STANDARD', 1.0),
            ('A4', 'PREMIUM', 1.2),
            ('A3', 'STANDARD', 1.5),
            ('A3', 'PREMIUM', 1.8),
            ('LEGAL', 'STANDARD', 1.3),
            ('LETTER', 'STANDARD', 1.2),
            ('CERTIFICATE', 'HIGH_QUALITY', 2.0),
            ('PHOTO', 'PHOTO_QUALITY', 2.5),
            ('CARDSTOCK', 'PREMIUM', 2.0),
            ('VANGUARD', 'HIGH_QUALITY', 2.2),
            ('PARCHMENT', 'PREMIUM', 1.8),
            ('RECYCLED', 'STANDARD', 1.1),
        ]

        for name, quality, multiplier in paper_types:
            obj, created = PaperType.objects.get_or_create(
                name=name,
                quality=quality,
                defaults={'price_multiplier': multiplier, 'is_available': True}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created: {name} - {quality}'))
            else:
                self.stdout.write(self.style.WARNING(f'Exists: {name} - {quality}'))

        self.stdout.write(self.style.SUCCESS('Successfully created all paper types'))