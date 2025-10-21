from django.contrib import admin
from .models import Customer, ContactPerson

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'company', 'customer_type', 'created_at']
    list_filter = ['customer_type', 'created_at']
    search_fields = ['name', 'email', 'company']

@admin.register(ContactPerson)
class ContactPersonAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'position', 'customer']
    search_fields = ['name', 'email']