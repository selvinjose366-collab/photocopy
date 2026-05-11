import json
import os
import uuid
import razorpay
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Order, Branch, PaperType
from .forms import OrderForm, CustomerDetailsForm, RegistrationForm, LoginForm
from .utils import (
    send_order_confirmation_email,
    send_admin_new_order_notification,
    send_order_ready_email,
    get_pdf_page_count,
    calculate_price
)

# Initialize Razorpay client
if hasattr(settings, 'RAZORPAY_KEY_ID') and settings.RAZORPAY_KEY_ID != 'rzp_test_YourTestKeyHere':
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
else:
    client = None


def home(request):
    branches = Branch.objects.filter(is_active=True)[:3]
    return render(request, 'home.html', {'branches': branches})


def user_register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            from django.contrib.auth.models import User
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists')
            elif User.objects.filter(email=email).exists():
                messages.error(request, 'Email already registered')
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
                user.save()
                messages.success(request, 'Registration successful! Please login.')
                return redirect('login')
    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password')
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


@login_required
def create_order(request):
    if request.method == 'POST':
        order_form = OrderForm(request.POST, request.FILES)

        if order_form.is_valid():
            order_data = order_form.cleaned_data
            pdf_file = request.FILES['pdf_file']

            # Save PDF temporarily
            file_name = f"order_{request.user.id}_{uuid.uuid4().hex[:8]}.pdf"
            file_path = default_storage.save(f'temp/{file_name}', ContentFile(pdf_file.read()))

            # Store in session
            request.session['temp_order'] = {
                'branch_id': order_data['branch'].id,
                'paper_type_id': order_data['paper_type'].id,
                'b_w_pages': order_data['b_w_pages'],
                'color_pages': order_data['color_pages'],
                'total_pages': order_data.get('total_pages', 0),
                'print_type': order_data.get('print_type', 'bw'),
                'temp_pdf_path': file_path
            }

            return redirect('customer_details')
        else:
            for error in order_form.errors.values():
                messages.error(request, error)
    else:
        order_form = OrderForm()

    branches = Branch.objects.filter(is_active=True)
    paper_types = PaperType.objects.filter(is_available=True)

    return render(request, 'create_order.html', {
        'form': order_form,
        'branches': branches,
        'paper_types': paper_types
    })


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def detect_pdf_pages(request):
    """AJAX endpoint to detect PDF page count"""
    print("=" * 50)
    print("PDF Detection Called")
    print("=" * 50)

    if not request.FILES:
        print("No files in request")
        return JsonResponse({'success': False, 'error': 'No file uploaded'})

    if 'pdf_file' not in request.FILES:
        print("No pdf_file in request.FILES")
        return JsonResponse({'success': False, 'error': 'No pdf_file field'})

    pdf_file = request.FILES['pdf_file']
    print(f"File: {pdf_file.name}, Size: {pdf_file.size} bytes")

    try:
        page_count = get_pdf_page_count(pdf_file)
        print(f"Pages detected: {page_count}")

        if page_count > 0:
            return JsonResponse({
                'success': True,
                'pages': page_count,
                'message': f'PDF has {page_count} pages'
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Could not read PDF pages. Please ensure it\'s a valid PDF.'
            })
    except Exception as e:
        print(f"Error: {str(e)}")
        return JsonResponse({'success': False, 'error': str(e)})


@csrf_exempt
@login_required
def calculate_price_ajax(request):
    """AJAX endpoint to calculate price in real-time"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            total_pages = int(data.get('total_pages', 0))
            print_type = data.get('print_type', 'bw')
            paper_type_id = data.get('paper_type_id')

            print(f"Calculating price: {total_pages} pages, {print_type}, paper_type_id={paper_type_id}")

            if print_type == 'bw':
                b_w_pages = total_pages
                color_pages = 0
            else:
                b_w_pages = 0
                color_pages = total_pages

            paper_type = PaperType.objects.get(id=paper_type_id)
            price_data = calculate_price(b_w_pages, color_pages, float(paper_type.price_multiplier))

            return JsonResponse({
                'success': True,
                'b_w_pages': b_w_pages,
                'color_pages': color_pages,
                'b_w_cost': price_data['b_w_cost'],
                'color_cost': price_data['color_cost'],
                'paper_cost': price_data['paper_cost'],
                'total': price_data['total']
            })
        except Exception as e:
            print(f"Price calculation error: {str(e)}")
            return JsonResponse({'success': False, 'error': str(e)}, status=400)

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def customer_details(request):
    if 'temp_order' not in request.session:
        messages.error(request, 'Please create an order first.')
        return redirect('create_order')

    if request.method == 'POST':
        form = CustomerDetailsForm(request.POST)
        if form.is_valid():
            request.session['customer_details'] = form.cleaned_data

            temp_order = request.session['temp_order']
            customer_data = request.session['customer_details']

            branch = get_object_or_404(Branch, id=temp_order['branch_id'])
            paper_type = get_object_or_404(PaperType, id=temp_order['paper_type_id'])

            # Create the order
            order = Order.objects.create(
                user=request.user,
                branch=branch,
                paper_type=paper_type,
                b_w_pages=temp_order['b_w_pages'],
                color_pages=temp_order['color_pages'],
                customer_name=customer_data['customer_name'],
                customer_email=customer_data['customer_email'],
                customer_phone=customer_data['customer_phone'],
                customer_address=customer_data['customer_address'],
                status='PENDING'
            )

            # Move temp PDF to order
            if temp_order.get('temp_pdf_path'):
                temp_path = default_storage.path(temp_order['temp_pdf_path'])
                if os.path.exists(temp_path):
                    with open(temp_path, 'rb') as f:
                        order.pdf_file.save(f"order_{order.order_id}.pdf", ContentFile(f.read()))
                    os.remove(temp_path)

            order.save()
            request.session['current_order_id'] = order.id

            # Send email notifications
            try:
                # 1. Send confirmation email to customer
                email_sent = send_order_confirmation_email(order)
                if email_sent:
                    print(f"✓ Confirmation email sent to {order.customer_email}")
                else:
                    print(f"✗ Failed to send confirmation email to {order.customer_email}")

                # 2. Send notification email to admin
                admin_email_sent = send_admin_new_order_notification(order)
                if admin_email_sent:
                    print(f"✓ Admin notification sent for order {order.order_id}")
                else:
                    print(f"✗ Failed to send admin notification for order {order.order_id}")

            except Exception as e:
                print(f"Email error: {str(e)}")
                # Don't stop the order process if email fails

            messages.success(request, f'Order created successfully! Order ID: {order.order_id}')
            return redirect('payment')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomerDetailsForm()

    temp_order = request.session['temp_order']
    paper_type = PaperType.objects.get(id=temp_order['paper_type_id'])
    price_data = calculate_price(
        temp_order['b_w_pages'],
        temp_order['color_pages'],
        float(paper_type.price_multiplier)
    )

    return render(request, 'order_summary.html', {
        'form': form,
        'total_pages': temp_order.get('total_pages', 0),
        'print_type': 'Black & White' if temp_order.get('print_type') == 'bw' else 'Color',
        'b_w_pages': temp_order['b_w_pages'],
        'color_pages': temp_order['color_pages'],
        'b_w_cost': price_data['b_w_cost'],
        'color_cost': price_data['color_cost'],
        'paper_cost': price_data['paper_cost'],
        'total': price_data['total']
    })


@login_required
def payment(request):
    order_id = request.session.get('current_order_id')
    if not order_id:
        messages.error(request, 'No order found. Please create an order.')
        return redirect('create_order')

    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != 'PENDING':
        messages.warning(request, 'Order already processed.')
        return redirect('my_orders')

    # Check if Razorpay is configured
    if not client:
        # Test mode - skip payment
        messages.info(request, 'Test Mode: Order placed successfully!')
        order.status = 'PAID'
        order.save()

        # Clear session
        request.session.pop('temp_order', None)
        request.session.pop('customer_details', None)
        request.session.pop('current_order_id', None)

        return redirect('order_success', order_id=order.id)

    try:
        razorpay_order = client.order.create({
            'amount': int(order.total_amount * 100),
            'currency': 'INR',
            'payment_capture': '1',
            'receipt': order.order_id,
            'notes': {
                'order_id': order.order_id,
                'user_email': order.customer_email
            }
        })

        order.razorpay_order_id = razorpay_order['id']
        order.save()

        context = {
            'order': order,
            'razorpay_order_id': razorpay_order['id'],
            'razorpay_key': settings.RAZORPAY_KEY_ID,
            'amount': order.total_amount,
            'user_email': order.customer_email,
            'user_phone': order.customer_phone,
            'user_name': order.customer_name
        }

        return render(request, 'payment.html', context)

    except Exception as e:
        messages.error(request, f'Payment failed: {str(e)}')
        return redirect('my_orders')


@login_required
def payment_success(request):
    if request.method == 'POST':
        razorpay_payment_id = request.POST.get('razorpay_payment_id')
        razorpay_order_id = request.POST.get('razorpay_order_id')
        razorpay_signature = request.POST.get('razorpay_signature')

        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }

        try:
            client.utility.verify_payment_signature(params_dict)

            order = Order.objects.get(razorpay_order_id=razorpay_order_id)
            order.razorpay_payment_id = razorpay_payment_id
            order.status = 'PAID'
            order.save()

            # Clear session
            request.session.pop('temp_order', None)
            request.session.pop('customer_details', None)
            request.session.pop('current_order_id', None)

            messages.success(request, f'Payment successful! Order ID: {order.order_id}')
            return redirect('order_success', order_id=order.id)

        except Exception as e:
            messages.error(request, f'Payment verification failed: {str(e)}')
            return redirect('payment')

    return redirect('home')


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_success.html', {'order': order})


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})