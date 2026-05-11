import PyPDF2
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.utils import timezone
from django.core.files.uploadedfile import UploadedFile


def get_pdf_page_count(pdf_file):
    """Extract total number of pages from uploaded PDF file"""
    try:
        if hasattr(pdf_file, 'seek'):
            pdf_file.seek(0)

        pdf_reader = PyPDF2.PdfReader(pdf_file)
        page_count = len(pdf_reader.pages)

        if hasattr(pdf_file, 'seek'):
            pdf_file.seek(0)

        print(f"✓ PDF detected: {page_count} pages")
        return page_count

    except Exception as e:
        print(f"✗ Error reading PDF: {str(e)}")
        return 0


def calculate_price(b_w_pages, color_pages, paper_type_multiplier=1.0):
    """Calculate total price based on page counts"""
    B_W_RATE = 1.5
    COLOR_RATE = 10
    PAPER_BASE_PRICE = 1

    b_w_cost = b_w_pages * B_W_RATE
    color_cost = color_pages * COLOR_RATE
    paper_cost = (b_w_pages + color_pages) * PAPER_BASE_PRICE * paper_type_multiplier
    total = b_w_cost + color_cost + paper_cost

    return {
        'b_w_cost': round(b_w_cost, 2),
        'color_cost': round(color_cost, 2),
        'paper_cost': round(paper_cost, 2),
        'total': round(total, 2)
    }


def send_order_confirmation_email(order):
    """Send order confirmation email to customer"""
    subject = f'Order Confirmation - {order.order_id}'

    context = {
        'order': order,
        'customer_name': order.customer_name,
        'order_id': order.order_id,
        'total_amount': order.total_amount,
        'branch_name': order.branch.name,
        'branch_address': order.branch.address,
        'branch_phone': order.branch.contact_number,
        'created_at': order.created_at,
        'b_w_pages': order.b_w_pages,
        'color_pages': order.color_pages,
        'paper_type': order.paper_type.get_name_display(),
    }

    html_message = render_to_string('email/order_confirmation.html', context)
    plain_message = strip_tags(html_message)

    try:
        email = EmailMultiAlternatives(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [order.customer_email]
        )
        email.attach_alternative(html_message, "text/html")
        email.send(fail_silently=False)

        print(f"✓ Order confirmation email sent to {order.customer_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send confirmation email: {str(e)}")
        return False


def send_admin_new_order_notification(order):
    """Send notification to admin when a new order is placed"""
    subject = f'🔔 New Order Received - {order.order_id}'

    context = {
        'order': order,
        'customer_name': order.customer_name,
        'customer_email': order.customer_email,
        'customer_phone': order.customer_phone,
        'customer_address': order.customer_address,
        'order_id': order.order_id,
        'total_amount': order.total_amount,
        'branch_name': order.branch.name,
        'branch_address': order.branch.address,
        'paper_type': order.paper_type.get_name_display(),
        'b_w_pages': order.b_w_pages,
        'color_pages': order.color_pages,
        'b_w_cost': order.b_w_cost,
        'color_cost': order.color_cost,
        'paper_cost': order.paper_cost,
        'created_at': order.created_at,
        'admin_url': 'http://127.0.0.1:8000/admin/orders/order/',
    }

    html_message = render_to_string('email/admin_new_order.html', context)
    plain_message = strip_tags(html_message)

    # Get admin emails from settings
    admin_emails = getattr(settings, 'ADMIN_EMAILS', [settings.ADMIN_EMAIL])

    try:
        email = EmailMultiAlternatives(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            admin_emails
        )
        email.attach_alternative(html_message, "text/html")
        email.send(fail_silently=False)

        print(f"✓ Admin notification sent to {', '.join(admin_emails)}")
        return True
    except Exception as e:
        print(f"✗ Failed to send admin notification: {str(e)}")
        return False


def send_order_ready_email(order):
    """Send notification to customer that their order is ready for pickup"""
    subject = f'✅ Your Order {order.order_id} is Ready for Pickup!'

    context = {
        'order': order,
        'customer_name': order.customer_name,
        'order_id': order.order_id,
        'total_amount': order.total_amount,
        'branch_name': order.branch.name,
        'branch_address': order.branch.address,
        'branch_phone': order.branch.contact_number,
        'branch_timings': f"{order.branch.opening_time.strftime('%I:%M %p')} - {order.branch.closing_time.strftime('%I:%M %p')}",
        'created_at': order.created_at,
        'b_w_pages': order.b_w_pages,
        'color_pages': order.color_pages,
        'paper_type': order.paper_type.get_name_display(),
        'pickup_deadline': (order.created_at + timezone.timedelta(days=7)).strftime('%d %B, %Y'),
    }

    html_message = render_to_string('email/order_ready.html', context)
    plain_message = strip_tags(html_message)

    try:
        email = EmailMultiAlternatives(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [order.customer_email]
        )
        email.attach_alternative(html_message, "text/html")
        email.send(fail_silently=False)

        print(f"✓ Ready notification sent to {order.customer_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send ready notification: {str(e)}")
        return False


def send_test_email(to_email):
    """Send a test email to verify configuration"""
    subject = 'PhotoCopy Pro - Email Test'
    message = 'This is a test email from PhotoCopy Pro. Your email configuration is working correctly!'

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [to_email],
            fail_silently=False,
        )
        print(f"✓ Test email sent to {to_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send test email: {str(e)}")
        return False