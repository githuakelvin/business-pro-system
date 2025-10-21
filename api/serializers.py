from rest_framework import serializers
from customers.models import Customer, ContactPerson, CustomerNote
from interactions.models import Interaction, Deal
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']

class ContactPersonSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    
    class Meta:
        model = ContactPerson
        fields = [
            'id', 'customer', 'customer_name', 'name', 'email', 'phone', 
            'position', 'department', 'is_primary', 'notes'
        ]
        read_only_fields = ['id']

class CustomerNoteSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = CustomerNote
        fields = [
            'id', 'customer', 'title', 'content', 'priority', 
            'is_important', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

class CustomerSerializer(serializers.ModelSerializer):
    contacts = ContactPersonSerializer(many=True, read_only=True)
    notes = CustomerNoteSerializer(many=True, read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    interaction_count = serializers.IntegerField(read_only=True)
    deal_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Customer
        fields = [
            'id', 'name', 'email', 'phone', 'company', 'industry', 
            'website', 'address', 'customer_type', 'source', 'tags',
            'assigned_to', 'assigned_to_name', 'created_by', 'created_by_name',
            'created_at', 'updated_at', 'last_contacted', 'is_archived', 'notes',
            'contacts', 'interaction_count', 'deal_count'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

class InteractionSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Interaction
        fields = [
            'id', 'customer', 'customer_name', 'interaction_type', 
            'subject', 'notes', 'created_by', 'created_by_name',
            'interaction_date', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at']

class DealSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Deal
        fields = [
            'id', 'customer', 'customer_name', 'title', 'value', 
            'status', 'expected_close_date', 'created_by', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

# Statistics Serializers
class CustomerStatsSerializer(serializers.Serializer):
    total_customers = serializers.IntegerField()
    leads = serializers.IntegerField()
    prospects = serializers.IntegerField()
    active_customers = serializers.IntegerField()
    vip_customers = serializers.IntegerField()
    inactive_customers = serializers.IntegerField()

class InteractionStatsSerializer(serializers.Serializer):
    total_interactions = serializers.IntegerField()
    unique_customers = serializers.IntegerField()
    unique_users = serializers.IntegerField()
    this_month_count = serializers.IntegerField()
    by_type = serializers.DictField()

class DealStatsSerializer(serializers.Serializer):
    total_deals = serializers.IntegerField()
    total_value = serializers.DecimalField(max_digits=12, decimal_places=2)
    avg_deal_size = serializers.DecimalField(max_digits=10, decimal_places=2)
    win_rate = serializers.FloatField()
    by_status = serializers.DictField()