from django.db import models
from django.contrib.auth.models import User
import uuid


class Branch(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    location = models.CharField(max_length=200, blank=True)
    contact_number = models.CharField(max_length=15)
    email = models.EmailField()
    opening_time = models.TimeField(default='09:00')
    closing_time = models.TimeField(default='21:00')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class PaperType(models.Model):
    PAPER_SIZES = [
        ('A4', 'A4 Paper'),
        ('A3', 'A3 Paper'),
        ('LEGAL', 'Legal Paper'),
        ('LETTER', 'Letter Paper'),
        ('CERTIFICATE', 'Certificate Paper'),
        ('PHOTO', 'Photo Paper'),
        ('CARDSTOCK', 'Cardstock'),
        ('VANGUARD', 'Vanguard Paper'),
        ('PARCHMENT', 'Parchment Paper'),
        ('RECYCLED', 'Recycled Paper'),
    ]

    PAPER_QUALITY = [
        ('STANDARD', 'Standard Quality'),
        ('PREMIUM', 'Premium Quality'),
        ('HIGH_QUALITY', 'High Quality'),
        ('PHOTO_QUALITY', 'Photo Quality'),
    ]

    name = models.CharField(max_length=50, choices=PAPER_SIZES)
    quality = models.CharField(max_length=20, choices=PAPER_QUALITY, default='STANDARD')
    price_multiplier = models.DecimalField(max_digits=3, decimal_places=2, default=1.00)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.get_name_display()} - {self.get_quality_display()}"

    class Meta:
        unique_together = ['name', 'quality']


class Order(models.Model):
    ORDER_STATUS = [
        ('PENDING', 'Pending Payment'),
        ('PAID', 'Payment Completed'),
        ('PROCESSING', 'Processing'),
        ('READY', 'Ready for Pickup'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    order_id = models.CharField(max_length=100, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='orders')
    paper_type = models.ForeignKey(PaperType, on_delete=models.CASCADE)

    b_w_pages = models.IntegerField(default=0)
    color_pages = models.IntegerField(default=0)
    b_w_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    color_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paper_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    pdf_file = models.FileField(upload_to='uploads/pdfs/', null=True, blank=True)

    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=15)
    customer_address = models.TextField()

    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='PENDING')
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    ready_notification_sent = models.BooleanField(default=False)
    ready_notification_sent_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.order_id:
            self.order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"

        B_W_RATE = 1.5
        COLOR_RATE = 10

        self.b_w_cost = self.b_w_pages * B_W_RATE
        self.color_cost = self.color_pages * COLOR_RATE

        paper_base_price = 1
        self.paper_cost = (self.b_w_pages + self.color_pages) * paper_base_price * float(
            self.paper_type.price_multiplier)

        self.total_amount = self.b_w_cost + self.color_cost + self.paper_cost

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_id} - {self.user.username}"

    class Meta:
        ordering = ['-created_at']