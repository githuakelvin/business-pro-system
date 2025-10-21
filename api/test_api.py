import requests
import json

# Your token from Django admin
TOKEN = "85036f12dbddb36d95ca80b86139e98387aa2762"
BASE_URL = "http://localhost:8000/api/v1/"

headers = {
    'Authorization': f'Token {TOKEN}',
    'Content-Type': 'application/json'
}

def create_customer():
    """Create a new customer"""
    customer_data = {
        "name": "Ian Githua",
        "email": "iangithua64@gmail.com",
        "phone": "0113503906",
        "company": "Doe Enterprises",
        "customer_type": "lead",
        "industry": "technology",
        "source": "website"
    }
    
    response = requests.post(
        f"{BASE_URL}customers/",
        headers=headers,
        json=customer_data
    )
    
    if response.status_code == 201:
        print("✅ Customer created successfully!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.json())

def get_customers():
    """Get all customers"""
    response = requests.get(
        f"{BASE_URL}customers/",
        headers=headers
    )
    
    if response.status_code == 200:
        customers = response.json()
        print(f"📋 Found {customers['count']} customers")
        for customer in customers['results']:
            print(f"  - {customer['name']} ({customer['email']})")
    else:
        print(f"❌ Error: {response.status_code}")

def get_customer_stats():
    """Get customer statistics"""
    response = requests.get(
        f"{BASE_URL}customers/stats/",
        headers=headers
    )
    
    if response.status_code == 200:
        stats = response.json()
        print("📊 Customer Statistics:")
        for key, value in stats.items():
            print(f"  - {key}: {value}")
    else:
        print(f"❌ Error: {response.status_code}")

# Run the functions
if __name__ == "__main__":
    print("🚀 Testing CRM API...")
    
    # Create a customer
    create_customer()
    
    # Get all customers
    get_customers()
    
    # Get statistics
    get_customer_stats()