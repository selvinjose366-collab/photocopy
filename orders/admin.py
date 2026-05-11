from django.contrib import admin
from django.contrib import messages
from django.utils import timezone
from django.utils.html import format_html
from django.http import HttpResponseRedirect
from django.urls import path
from .models import Branch, PaperType, Order
from .utils import send_order_ready_email, send_order_confirmation_email


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_number', 'email', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'address']


@admin.register(PaperType)
class PaperTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'quality', 'price_multiplier', 'is_available']
    list_filter = ['is_available']
    search_fields = ['name']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'customer_name', 'customer_email', 'branch', 'total_amount', 'status_badge',
                    'created_at']
    list_filter = ['status', 'branch', 'created_at']
    search_fields = ['order_id', 'customer_name', 'customer_email', 'customer_phone']
    readonly_fields = ['order_id', 'razorpay_order_id', 'razorpay_payment_id', 'created_at', 'updated_at']

    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'user', 'status', 'total_amount', 'created_at')
        }),
        ('Customer Details', {
            'fields': ('customer_name', 'customer_email', 'customer_phone', 'customer_address')
        }),
        ('Print Details', {
            'fields': ('branch', 'paper_type', 'b_w_pages', 'color_pages', 'b_w_cost', 'color_cost', 'paper_cost',
                       'pdf_file')
        }),
        ('Payment Information', {
            'fields': ('razorpay_order_id', 'razorpay_payment_id')
        }),
    )

    def status_badge(self, obj):
        """Display status with colored badge"""
        status_colors = {
            'PENDING': '#ff9800',
            'PAID': '#2196f3',
            'PROCESSING': '#9c27b0',
            'READY': '#4caf50',
            'COMPLETED': '#9e9e9e',
            'CANCELLED': '#f44336',
        }
        color = status_colors.get(obj.status, '#9e9e9e')
        status_display = obj.get_status_display()
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 11px; font-weight: 500;">{}</span>',
            color, status_display
        )

    status_badge.short_description = 'Status'

    actions = ['mark_as_ready', 'send_ready_notification']

    def mark_as_ready(self, request, queryset):
        """Mark selected orders as ready for pickup"""
        count = queryset.update(status='READY')
        self.message_user(request, f'✅ {count} order(s) marked as READY for pickup.', messages.SUCCESS)

    mark_as_ready.short_description = "📦 Mark as READY"

    def send_ready_notification(self, request, queryset):
        """Send ready notification email to customers"""
        sent_count = 0
        failed_count = 0

        for order in queryset:
            if order.status == 'READY':
                if send_order_ready_email(order):
                    sent_count += 1
                else:
                    failed_count += 1
            else:
                self.message_user(
                    request,
                    f'⚠️ Order {order.order_id} is not in READY status. Mark it as READY first.',
                    messages.WARNING
                )

        if sent_count > 0:
            self.message_user(
                request,
                f'📧 Successfully sent {sent_count} notification(s). Failed: {failed_count}',
                messages.SUCCESS
            )
        else:
            self.message_user(
                request,
                '⚠️ No notifications sent. Make sure orders are marked as READY.',
                messages.WARNING
            )

    send_ready_notification.short_description = "📧 Send READY notification email"