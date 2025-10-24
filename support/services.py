import requests
from django.conf import settings
from django.contrib.auth.models import User, timezone

class SupportIntegrationService:
    def __init__(self):
        self.crm_base_url = getattr(settings, 'CRM_BASE_URL', '')
        self.erp_base_url = getattr(settings, 'ERP_BASE_URL', '')
        self.api_key = getattr(settings, 'CRM_API_KEY', '')
    
    def get_customer_full_history(self, crm_contact_id):
        """Get complete customer history from CRM and ERP"""
        try:
            # Get CRM data
            crm_headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            # Get contact details from CRM
            crm_response = requests.get(
                f'{self.crm_base_url}/api/contacts/{crm_contact_id}/',
                headers=crm_headers,
                timeout=30
            )
            
            # Get purchase history from ERP
            erp_response = requests.get(
                f'{self.erp_base_url}/api/customer-history/{crm_contact_id}/',
                timeout=30
            )
            
            # Get support tickets
            from .models import Ticket
            support_tickets = Ticket.objects.filter(
                crm_contact_id=crm_contact_id
            ).order_by('-created_at')
            
            customer_data = {}
            
            if crm_response.status_code == 200:
                customer_data['crm_info'] = crm_response.json()
            
            if erp_response.status_code == 200:
                customer_data['purchase_history'] = erp_response.json().get('purchase_history', [])
            
            customer_data['support_tickets'] = [
                {
                    'ticket_number': ticket.ticket_number,
                    'subject': ticket.subject,
                    'status': ticket.status,
                    'created_at': ticket.created_at.isoformat(),
                    'priority': ticket.priority
                } for ticket in support_tickets
            ]
            
            return customer_data
            
        except Exception as e:
            print(f"Customer History Error: {str(e)}")
            return {}
    
    def check_at_risk_customer(self, crm_contact_id):
        """Check if customer is at risk based on support interactions"""
        try:
            from .models import Ticket
            
            # Get recent high-priority tickets
            recent_high_priority = Ticket.objects.filter(
                crm_contact_id=crm_contact_id,
                priority__in=['high', 'urgent'],
                created_at__gte=timezone.now() - timezone.timedelta(days=30)
            ).count()
            
            # Get unresolved tickets
            unresolved_tickets = Ticket.objects.filter(
                crm_contact_id=crm_contact_id,
                status__in=['open', 'in_progress']
            ).count()
            
            is_at_risk = recent_high_priority >= 3 or unresolved_tickets >= 5
            
            if is_at_risk:
                self._trigger_crm_alert(crm_contact_id, {
                    'reason': 'High support ticket volume',
                    'high_priority_tickets': recent_high_priority,
                    'unresolved_tickets': unresolved_tickets
                })
            
            return is_at_risk
            
        except Exception as e:
            print(f"At-Risk Check Error: {str(e)}")
            return False
    
    def _trigger_crm_alert(self, crm_contact_id, alert_data):
        """Trigger alert in CRM for at-risk customer"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            requests.post(
                f'{self.crm_base_url}/api/contacts/{crm_contact_id}/alerts/',
                headers=headers,
                json=alert_data,
                timeout=30
            )
            
        except Exception as e:
            print(f"CRM Alert Error: {str(e)}")