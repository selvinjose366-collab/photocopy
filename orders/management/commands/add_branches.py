from django.core.management.base import BaseCommand
from orders.models import Branch
from datetime import time


class Command(BaseCommand):
    help = 'Add sample branches to the database'

    def handle(self, *args, **options):
        branches = [
            {
                'name': 'Downtown Branch',
                'address': '123 MG Road, Near Metro Station, Bengaluru - 560001',
                'location': 'https://maps.google.com/?q=12.9716,77.5946',
                'contact_number': '+91 9876543210',
                'email': 'downtown@photocopypro.com',
                'opening_time': time(9, 0),
                'closing_time': time(21, 0),
                'is_active': True
            },
            {
                'name': 'North Branch',
                'address': '456 Sector 62, Near Park, Noida - 201301',
                'location': 'https://maps.google.com/?q=28.6139,77.2090',
                'contact_number': '+91 9876543211',
                'email': 'north@photocopypro.com',
                'opening_time': time(9, 30),
                'closing_time': time(20, 30),
                'is_active': True
            },
            {
                'name': 'South Branch',
                'address': '789 Anna Salai, Near Express Avenue, Chennai - 600002',
                'location': 'https://maps.google.com/?q=13.0827,80.2707',
                'contact_number': '+91 9876543212',
                'email': 'south@photocopypro.com',
                'opening_time': time(10, 0),
                'closing_time': time(22, 0),
                'is_active': True
            },
            {
                'name': 'West Branch',
                'address': '321 Linking Road, Bandra West, Mumbai - 400050',
                'location': 'https://maps.google.com/?q=19.0760,72.8777',
                'contact_number': '+91 9876543213',
                'email': 'west@photocopypro.com',
                'opening_time': time(8, 30),
                'closing_time': time(20, 0),
                'is_active': True
            },
            {
                'name': 'East Branch',
                'address': '654 Park Street, Kolkata - 700016',
                'location': 'https://maps.google.com/?q=22.5726,88.3639',
                'contact_number': '+91 9876543214',
                'email': 'east@photocopypro.com',
                'opening_time': time(10, 0),
                'closing_time': time(19, 0),
                'is_active': True
            }
        ]

        for branch_data in branches:
            branch, created = Branch.objects.get_or_create(
                name=branch_data['name'],
                defaults=branch_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created branch: {branch.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Branch already exists: {branch.name}'))

        total = Branch.objects.count()
        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully added branches! Total: {total} branches'))
