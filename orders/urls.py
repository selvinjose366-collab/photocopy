from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.user_register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('create-order/', views.create_order, name='create_order'),
    path('detect-pdf-pages/', views.detect_pdf_pages, name='detect_pdf_pages'),
    path('calculate-price/', views.calculate_price_ajax, name='calculate_price'),
    path('customer-details/', views.customer_details, name='customer_details'),
    path('payment/', views.payment, name='payment'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
    path('my-orders/', views.my_orders, name='my_orders'),
]