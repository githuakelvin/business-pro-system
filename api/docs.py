"""
CRM System API Documentation

Base URL: /api/v1/

Authentication:
All API endpoints require authentication using Token Authentication.
Include the token in the Authorization header: "Token <your_token>"

Endpoints:

## Customers
- GET /api/v1/customers/ - List all customers
- POST /api/v1/customers/ - Create a new customer
- GET /api/v1/customers/{id}/ - Retrieve a customer
- PUT /api/v1/customers/{id}/ - Update a customer
- DELETE /api/v1/customers/{id}/ - Delete a customer
- GET /api/v1/customers/stats/ - Customer statistics

## Interactions
- GET /api/v1/interactions/ - List all interactions
- POST /api/v1/interactions/ - Create a new interaction
- GET /api/v1/interactions/stats/ - Interaction statistics

## Deals
- GET /api/v1/deals/ - List all deals
- POST /api/v1/deals/ - Create a new deal
- GET /api/v1/deals/stats/ - Deal statistics

Example Request:

"""