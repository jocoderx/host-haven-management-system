from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    # Public landing as home
    path('', views.landing, name='home'),
    path('dashboard/', views.home, name='dashboard'),

    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_add, name='customer_add'),
    path('customers/edit/<int:pk>/', views.customer_edit, name='customer_edit'),
    path('customers/delete/<int:pk>/', views.customer_delete, name='customer_delete'),

    # Rooms
    path('rooms/', views.room_list, name='room_list'),
    path('rooms/add/', views.room_add, name='room_add'),
    path('rooms/edit/<int:pk>/', views.room_edit, name='room_edit'),
    path('rooms/delete/<int:pk>/', views.room_delete, name='room_delete'),

    # Invoices
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/add/', views.invoice_add, name='invoice_add'),
    path('invoices/<int:pk>/', views.invoice_detail, name='invoice_detail'),

    # Payments
    path('payments/add/<int:invoice_id>/', views.payment_add, name='payment_add'),

    path('invoices/download/<int:pk>/', views.download_invoice_pdf, name='download_invoice_pdf'),

    # Food / orders
    path('food/menu/', views.food_menu, name='food_menu'),
    path('food/order/add/<int:invoice_id>/', views.food_order_add, name='food_order_add'),
    path('food/orders/<int:invoice_id>/', views.food_orders_for_invoice, name='food_orders_for_invoice'),
    path('food/orders/pending/', views.food_orders_pending, name='food_orders_pending'),
    path('guest/order/', views.public_food_order, name='public_food_order'),
    path('guest/order/menu/', views.public_food_order_menu, name='public_food_order_menu'),
    path('guest/order/thanks/<int:order_id>/', views.public_order_thanks, name='public_order_thanks'),
    # Guest ordering QR
    path('guest/order/qr/', views.guest_order_qr, name='guest_order_qr'),

    # Service request / QR token
    path('service/token/create/<int:invoice_id>/', views.create_service_token, name='create_service_token'),
    path('service/token/<uuid:token>/', views.service_token_detail, name='service_token_detail'),
    path('service/request/<uuid:token>/', views.service_request_via_token, name='service_request_via_token'),
    path('service/thanks/<int:request_id>/', views.service_request_thanks, name='service_request_thanks'),
    path('service/requests/', views.service_requests_list, name='service_requests_list'),
    path('notifications/mark-read/<int:pk>/', views.mark_notification_read, name='mark_notification_read'),
]
