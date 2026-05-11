from django.apps import AppConfig
import sys


class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'orders'

    def ready(self):
        """Apply Python 3.14 compatibility patches"""
        # Apply patches for Python 3.14+
        if sys.version_info >= (3, 14):
            try:
                from . import context_patch
                print("✓ Python 3.14 compatibility patches applied successfully")
            except Exception as e:
                print(f"Warning: Could not apply all patches - {e}")