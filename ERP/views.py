from django.shortcuts import render

# Create your views here.
from django.db import models
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
import json
from .models import Product, Inventory, Order
from .services import ERPService, CRMToERPIntegration

@require_GET
def inventory_check(request, sku):
    """API endpoint for CRM to check inventory"""
    erp_service = ERPService()
    inventory_data = erp_service.get_inventory_level(sku)
    
    if inventory_data:
        return JsonResponse(inventory_data)
    else:
        return JsonResponse({'error': 'Product not found'}, status=404)

@require_GET
def customer_purchase_history(request, crm_contact_id):
    """API endpoint for CRM to get customer purchase history"""
    integration = CRMToERPIntegration()
    history = integration.get_customer_purchase_history(crm_contact_id)
    
    return JsonResponse({'purchase_history': history})

@csrf_exempt
@require_POST
def create_order_from_crm(request):
    """API endpoint for CRM to create orders"""
    try:
        data = json.loads(request.body)
        erp_service = ERPService()
        order = erp_service.create_order_from_crm(data)
        
        if order:
            return JsonResponse({
                'success': True,
                'order_number': order.order_number,
                'order_id': order.id
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Failed to create order'
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

def ERP_dashboard(request):
    """ERP Dashboard"""
    products = Product.objects.filter(is_active=True)
    low_stock = Inventory.objects.filter(quantity__lte=models.F('reorder_level'))
    recent_orders = Order.objects.all().order_by('-order_date')[:10]
    
    pending_orders = Order.objects.exclude(status='delivered').count()
    
    context = {
        'total_products': products.count(),
        'low_stock_items': low_stock.count(),
        'recent_orders': recent_orders,
        'pending_orders': pending_orders, 
    }
    return render(request, 'erp/dashboard.html', context)


# erp/views.py (additional views)
def products_list(request):
    products = Product.objects.filter(is_active=True)
    return render(request, 'erp/products_list.html', {'products': products})

def product_create(request):
    if request.method == 'POST':
        # Handle product creation
        pass
    return render(request, 'erp/product_create.html')

def inventory_list(request):
    inventory = Inventory.objects.select_related('product').all()
    return render(request, 'erp/inventory_list.html', {'inventory': inventory})

def orders_list(request):
    orders = Order.objects.select_related('customer').all().order_by('-order_date')
    return render(request, 'erp/orders_list.html', {'orders': orders})

def order_create(request):
    if request.method == 'POST':
        # Handle order creation
        pass
    return render(request, 'erp/order_create.html')

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from .models import Product, Inventory, Order, Customer, OrderItem, Invoice

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    inventory = get_object_or_404(Inventory, product=product)
    return render(request, 'erp/product_detail.html', {'product': product, 'inventory': inventory})

def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_items = order.orderitem_set.select_related('product')
    return render(request, 'erp/order_detail.html', {'order': order, 'order_items': order_items})

def customers_list(request):
    customers = Customer.objects.all()
    return render(request, 'erp/customers_list.html', {'customers': customers})

def invoices_list(request):
    invoices = Invoice.objects.select_related('order').all()
    return render(request, 'erp/invoices_list.html', {'invoices': invoices})

def api_products(request):
    products = Product.objects.filter(is_active=True)
    products_data = [{'id': p.id, 'sku': p.sku, 'name': p.name, 'price': str(p.price)} for p in products]
    return JsonResponse({'products': products_data})

# Add these API views
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
@api_view(['GET'])
def api_products(request):
    """API endpoint to get all products"""
    products = Product.objects.filter(is_active=True)
    products_data = [
        {
            'id': product.id,
            'sku': product.sku,
            'name': product.name,
            'description': product.description,
            'price': str(product.price),
            'cost': str(product.cost),
            'category': product.category,
            'is_active': product.is_active,
        }
        for product in products
    ]
    return JsonResponse({'products': products_data, 'count': len(products_data)})

@api_view(['GET'])
def api_orders(request):
    """API endpoint to get all orders"""
    orders = Order.objects.select_related('customer').all().order_by('-order_date')
    orders_data = [
        {
            'id': order.id,
            'order_number': order.order_number,
            'customer_name': order.customer.name,
            'customer_email': order.customer.email,
            'status': order.status,
            'total_amount': str(order.total_amount),
            'order_date': order.order_date.isoformat(),
            'crm_deal_id': order.crm_deal_id,
        }
        for order in orders
    ]
    return JsonResponse({'orders': orders_data, 'count': len(orders_data)})

@api_view(['GET'])
def api_customers(request):
    """API endpoint to get ERP customers"""
    customers = Customer.objects.all()
    customers_data = [
        {
            'id': customer.id,
            'crm_contact_id': customer.crm_contact_id,
            'name': customer.name,
            'email': customer.email,
            'phone': customer.phone,
            'credit_limit': str(customer.credit_limit),
            'payment_terms': customer.payment_terms,
        }
        for customer in customers
    ]
    return JsonResponse({'customers': customers_data, 'count': len(customers_data)})