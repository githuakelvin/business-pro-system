import requests
import json
from django.conf import settings
from django.core.exceptions import ValidationError

class CRMIntegrationService:
    def __init__(self):
        self.crm_base_url = getattr(settings, 'CRM_BASE_URL', '')
        self.api_key = getattr(settings, 'CRM_API_KEY', '')
    
    def create_contact(self, lead_data):
        """Create contact in CRM"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'email': lead_data['email'],
                'first_name': lead_data['first_name'],
                'last_name': lead_data['last_name'],
                'company': lead_data.get('company', ''),
                'phone': lead_data.get('phone', ''),
                'source': 'marketing_automation'
            }
            
            response = requests.post(
                f'{self.crm_base_url}/api/contacts/',
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 201:
                return response.json().get('id')
            else:
                print(f"CRM API Error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"CRM Integration Error: {str(e)}")
            return None
    
    def update_contact_activity(self, contact_id, activity_data):
        """Update contact with marketing activity"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.patch(
                f'{self.crm_base_url}/api/contacts/{contact_id}/activity/',
                headers=headers,
                json=activity_data,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"CRM Activity Update Error: {str(e)}")
            return False
    
    def assign_to_sales_rep(self, contact_id):
        """Assign qualified lead to sales rep"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                f'{self.crm_base_url}/api/contacts/{contact_id}/assign/',
                headers=headers,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"CRM Assignment Error: {str(e)}")
            return False