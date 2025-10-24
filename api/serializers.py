# api/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from marketing.models import Lead, Campaign, WebForm
from ERP.models import Product, Order, Customer, Inventory
from support.models import Ticket, KnowledgeBaseArticle
from interactions.models import Customer as CRMCustomer, Interaction, Deal

# User Serializers
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_staff']
        read_only_fields = ['id', 'is_staff']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password_confirm']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user

# Marketing Serializers
class LeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at']

class CampaignSerializer(serializers.ModelSerializer):
    lead_count = serializers.SerializerMethodField()

    class Meta:
        model = Campaign
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

    def get_lead_count(self, obj):
        return Lead.objects.filter(source=obj.name).count()

class WebFormSerializer(serializers.ModelSerializer):
    submission_count = serializers.SerializerMethodField()

    class Meta:
        model = WebForm
        fields = '__all__'
        read_only_fields = ['id', 'embed_code', 'created_at']

    def get_submission_count(self, obj):
        from marketing.models import LeadActivity
        return LeadActivity.objects.filter(
            activity_type='form_submit',
            details__form_name=obj.name
        ).count()

# ERP Serializers
class ProductSerializer(serializers.ModelSerializer):
    inventory_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

    def get_inventory_count(self, obj):
        try:
            inventory = Inventory.objects.get(product=obj)
            return inventory.quantity
        except Inventory.DoesNotExist:
            return 0

class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)

    class Meta:
        model = Inventory
        fields = '__all__'
        read_only_fields = ['id', 'last_updated']

class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    customer_email = serializers.CharField(source='customer.email', read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['id', 'order_number', 'order_date']

class ERPCustomerSerializer(serializers.ModelSerializer):
    total_orders = serializers.SerializerMethodField()
    total_spent = serializers.SerializerMethodField()

    class Meta:
        model = Customer
        fields = '__all__'
        read_only_fields = ['id']

    def get_total_orders(self, obj):
        return Order.objects.filter(customer=obj).count()

    def get_total_spent(self, obj):
        from django.db.models import Sum
        total = Order.objects.filter(customer=obj).aggregate(Sum('total_amount'))
        return total['total_amount__sum'] or 0

# Support Serializers
class TicketSerializer(serializers.ModelSerializer):
    assigned_agent_name = serializers.CharField(source='assigned_agent.get_full_name', read_only=True)
    activity_count = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = '__all__'
        read_only_fields = ['id', 'ticket_number', 'created_at', 'updated_at']

    def get_activity_count(self, obj):
        from support.models import TicketActivity
        return TicketActivity.objects.filter(ticket=obj).count()

class KnowledgeBaseArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = KnowledgeBaseArticle
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'view_count']

# CRM Serializers
class CRMCustomerSerializer(serializers.ModelSerializer):
    interaction_count = serializers.SerializerMethodField()
    deal_count = serializers.SerializerMethodField()

    class Meta:
        model = CRMCustomer
        fields = '__all__'

    def get_interaction_count(self, obj):
        return Interaction.objects.filter(customer=obj).count()

    def get_deal_count(self, obj):
        return Deal.objects.filter(customer=obj).count()

class InteractionSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)

    class Meta:
        model = Interaction
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

class DealSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    interaction_count = serializers.SerializerMethodField()

    class Meta:
        model = Deal
        fields = '__all__'
        read_only_fields = ['id', 'created_at']

    def get_interaction_count(self, obj):
        return Interaction.objects.filter(customer=obj.customer).count()