import requests
from django.conf import settings
from .models import Inventory, Order, Customer

class ERPService:
    def get_inventory_level(self, product_sku):
        """Get current inventory level for a product"""
        try:
            inventory = Inventory.objects.select_related('product').get(
                product__sku=product_sku
            )
            return {
                'sku': product_sku,
                'quantity': inventory.quantity,
                'reorder_level': inventory.reorder_level,
                'in_stock': inventory.quantity > 0
            }
        except Inventory.DoesNotExist:
            return None
    
    def create_order_from_crm(self, deal_data):
        """Create order in ERP when deal is closed in CRM"""
        try:
            # Find or create customer
            customer, created = Customer.objects.get_or_create(
                crm_contact_id=deal_data['contact_id'],
                defaults={
                    'name': deal_data['contact_name'],
                    'email': deal_data['contact_email'],
                }
            )
            
            # Create order
            order = Order.objects.create(
                order_number=self._generate_order_number(),
                customer=customer,
                crm_deal_id=deal_data['deal_id'],
                status='confirmed'
            )
            
            # Add order items
            total_amount = 0
            for item in deal_data['items']:
                # Check inventory
                inventory = self.get_inventory_level(item['sku'])
                if not inventory or inventory['quantity'] < item['quantity']:
                    raise Exception(f"Insufficient inventory for {item['sku']}")
                
                line_total = item['quantity'] * item['unit_price']
                order.orderitem_set.create(
                    product=inventory.product,
                    quantity=item['quantity'],
                    unit_price=item['unit_price'],
                    line_total=line_total
                )
                total_amount += line_total
            
            order.total_amount = total_amount
            order.save()
            
            return order
            
        except Exception as e:
            print(f"ERP Order Creation Error: {str(e)}")
            return None
    
    def _generate_order_number(self):
        """Generate unique order number"""
        from django.utils import timezone
        return f"ORD-{timezone.now().strftime('%Y%m%d-%H%M%S')}"

class CRMToERPIntegration:
    def __init__(self):
        self.crm_base_url = getattr(settings, 'CRM_BASE_URL', '')
        self.api_key = getattr(settings, 'CRM_API_KEY', '')
    
    def get_customer_purchase_history(self, crm_contact_id):
        """Get customer's purchase history from ERP for CRM"""
        try:
            orders = Order.objects.filter(
                customer__crm_contact_id=crm_contact_id
            ).select_related('customer').prefetch_related('orderitem_set')
            
            history = []
            for order in orders:
                history.append({
                    'order_number': order.order_number,
                    'order_date': order.order_date.isoformat(),
                    'status': order.status,
                    'total_amount': float(order.total_amount),
                    'items': [
                        {
                            'product': item.product.name,
                            'quantity': item.quantity,
                            'unit_price': float(item.unit_price)
                        } for item in order.orderitem_set.all()
                    ]
                })
            
            return history
            
        except Exception as e:
            print(f"Purchase History Error: {str(e)}")
            return []