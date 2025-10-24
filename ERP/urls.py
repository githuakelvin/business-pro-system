from django.urls import path
from . import views

app_name = 'ERP'

urlpatterns = [
    path('', views.ERP_dashboard, name='dashboard'),
    path('products/', views.products_list, name='products_list'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('orders/', views.orders_list, name='orders_list'),
    path('orders/create/', views.order_create, name='order_create'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('customers/', views.customers_list, name='customers_list'),
    path('invoices/', views.invoices_list, name='invoices_list'),
    
    # API Endpoints
    path('api/inventory/<str:sku>/', views.inventory_check, name='api_inventory_check'),
    path('api/customer-history/<str:crm_contact_id>/', views.customer_purchase_history, name='api_customer_history'),
    path('api/orders/create/', views.create_order_from_crm, name='api_create_order'),
    path('api/products/', views.api_products, name='api_products'),
]