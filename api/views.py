# api/views.py
from rest_framework import viewsets, status, filters
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.pagination import PageNumberPagination
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.db import models
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend

# Import serializers
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    LeadSerializer,
    CampaignSerializer,
    WebFormSerializer,
    ProductSerializer,
    InventorySerializer,
    OrderSerializer,
    ERPCustomerSerializer,
    TicketSerializer,
    KnowledgeBaseArticleSerializer,
    CRMCustomerSerializer,
    InteractionSerializer,
    DealSerializer
)

# Import models from respective apps
from marketing.models import Lead, Campaign, WebForm, LeadActivity
from ERP.models import Product, Order, Customer, Inventory
from support.models import Ticket, KnowledgeBaseArticle, TicketActivity
from interactions.models import Customer as CRMCustomer, Interaction, Deal

# Custom Pagination
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

# Authentication Views
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Register a new user
    """
    serializer = UserRegistrationSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        
        # Return user data
        user_data = UserSerializer(user).data
        return Response({
            'user': user_data,
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """
    Get current user profile
    """
    serializer = UserSerializer(request.user)
    return Response({
        'user': serializer.data
    })

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """
    Update user profile
    """
    user = request.user
    serializer = UserSerializer(user, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({
            'user': serializer.data,
            'message': 'Profile updated successfully'
        })
    
    return Response({
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

# Marketing API Views
class LeadViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing leads
    """
    queryset = Lead.objects.all().order_by('-created_at')
    serializer_class = LeadSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    #filterset_fields = ['status', 'source']
    search_fields = ['first_name', 'last_name', 'email', 'company']
    ordering_fields = ['created_at', 'updated_at', 'status']

    @action(detail=True, methods=['post'])
    def qualify(self, request, pk=None):
        """
        Qualify a lead
        """
        lead = self.get_object()
        if lead.status != 'qualified':
            lead.status = 'qualified'
            lead.save()
            
            # Log activity
            LeadActivity.objects.create(
                lead=lead,
                activity_type='qualified',
                details={'qualified_by': request.user.username}
            )
            
            serializer = self.get_serializer(lead)
            return Response({
                'lead': serializer.data,
                'message': 'Lead qualified successfully'
            })
        return Response({
            'message': 'Lead is already qualified'
        }, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def convert(self, request, pk=None):
        """
        Convert a lead to customer
        """
        lead = self.get_object()
        if lead.status != 'converted':
            lead.status = 'converted'
            lead.save()
            
            # Log activity
            LeadActivity.objects.create(
                lead=lead,
                activity_type='converted',
                details={'converted_by': request.user.username}
            )
            
            serializer = self.get_serializer(lead)
            return Response({
                'lead': serializer.data,
                'message': 'Lead converted successfully'
            })
        return Response({
            'message': 'Lead is already converted'
        }, status=status.HTTP_400_BAD_REQUEST)

class CampaignViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing campaigns
    """
    queryset = Campaign.objects.all().order_by('-created_at')
    serializer_class = CampaignSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    #filterset_fields = ['status']
    search_fields = ['name', 'description']

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """
        Activate a campaign
        """
        campaign = self.get_object()
        campaign.status = 'active'
        campaign.save()
        serializer = self.get_serializer(campaign)
        return Response({
            'campaign': serializer.data,
            'message': 'Campaign activated successfully'
        })

class WebFormViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing web forms
    """
    queryset = WebForm.objects.all().order_by('-created_at')
    serializer_class = WebFormSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """
        Toggle form active status
        """
        web_form = self.get_object()
        web_form.is_active = not web_form.is_active
        web_form.save()
        serializer = self.get_serializer(web_form)
        return Response({
            'web_form': serializer.data,
            'message': f"Form {'activated' if web_form.is_active else 'deactivated'} successfully"
        })

# ERP API Views
class ProductViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing products
    """
    queryset = Product.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
   # filterset_fields = ['category', 'is_active']
    search_fields = ['name', 'sku', 'description']

class InventoryViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing inventory
    """
    queryset = Inventory.objects.all().order_by('-last_updated')
    serializer_class = InventorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend]

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """
        Get low stock items
        """
        low_stock = Inventory.objects.filter(quantity__lte=models.F('reorder_level'))
        page = self.paginate_queryset(low_stock)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(low_stock, many=True)
        return Response(serializer.data)

class OrderViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing orders
    """
    queryset = Order.objects.all().order_by('-order_date')
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
   # filterset_fields = ['status']
    search_fields = ['order_number', 'customer__name']

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """
        Update order status
        """
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status in dict(Order.ORDER_STATUS):
            old_status = order.status
            order.status = new_status
            order.save()
            
            serializer = self.get_serializer(order)
            return Response({
                'order': serializer.data,
                'message': f'Order status changed from {old_status} to {new_status}'
            })
        
        return Response({
            'error': 'Invalid status'
        }, status=status.HTTP_400_BAD_REQUEST)

class ERPCustomerViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing ERP customers
    """
    queryset = Customer.objects.all()
    serializer_class = ERPCustomerSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['name', 'email']

# Support API Views
class TicketViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing support tickets
    """
    queryset = Ticket.objects.all().order_by('-created_at')
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    #filterset_fields = ['status', 'priority']
    search_fields = ['ticket_number', 'subject', 'customer_name', 'customer_email']

    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """
        Add note to ticket
        """
        ticket = self.get_object()
        note = request.data.get('note', '')
        
        if note:
            TicketActivity.objects.create(
                ticket=ticket,
                user=request.user,
                activity_type='note',
                description=note
            )
            
            # Update ticket updated_at
            ticket.updated_at = timezone.now()
            ticket.save()
            
            return Response({
                'message': 'Note added successfully'
            })
        
        return Response({
            'error': 'Note content is required'
        }, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """
        Update ticket status
        """
        ticket = self.get_object()
        new_status = request.data.get('status')
        
        if new_status in dict(Ticket.STATUS_CHOICES):
            old_status = ticket.status
            ticket.status = new_status
            
            # Set resolved_at if status is resolved
            if new_status == 'resolved' and not ticket.resolved_at:
                ticket.resolved_at = timezone.now()
            
            ticket.save()
            
            # Log status change
            TicketActivity.objects.create(
                ticket=ticket,
                user=request.user,
                activity_type='status_change',
                description=f'Status changed from {old_status} to {new_status}'
            )
            
            serializer = self.get_serializer(ticket)
            return Response({
                'ticket': serializer.data,
                'message': f'Ticket status updated to {new_status}'
            })
        
        return Response({
            'error': 'Invalid status'
        }, status=status.HTTP_400_BAD_REQUEST)

class KnowledgeBaseArticleViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing knowledge base articles
    """
    queryset = KnowledgeBaseArticle.objects.filter(is_published=True).order_by('-created_at')
    serializer_class = KnowledgeBaseArticleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    #filterset_fields = ['category']
    search_fields = ['title', 'content', 'category']

    @action(detail=True, methods=['post'])
    def increment_views(self, request, pk=None):
        """
        Increment article view count
        """
        article = self.get_object()
        article.view_count += 1
        article.save()
        return Response({
            'view_count': article.view_count,
            'message': 'View count updated'
        })

# CRM API Views
class CRMCustomerViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing CRM customers
    """
    queryset = CRMCustomer.objects.all()
    serializer_class = CRMCustomerSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['first_name', 'last_name', 'email', 'company']

class InteractionViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing customer interactions
    """
    queryset = Interaction.objects.all().order_by('-created_at')
    serializer_class = InteractionSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    #filterset_fields = ['interaction_type']
    search_fields = ['notes', 'customer__name']

class DealViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing deals
    """
    queryset = Deal.objects.all().order_by('-created_at')
    serializer_class = DealSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    #filterset_fields = ['status', 'stage']
    search_fields = ['title', 'customer__name']

    @action(detail=True, methods=['post'])
    def update_stage(self, request, pk=None):
        """
        Update deal stage
        """
        deal = self.get_object()
        new_stage = request.data.get('stage')
        
        if new_stage in dict(Deal.STAGE_CHOICES):
            old_stage = deal.stage
            deal.stage = new_stage
            deal.save()
            
            serializer = self.get_serializer(deal)
            return Response({
                'deal': serializer.data,
                'message': f'Deal stage updated from {old_stage} to {new_stage}'
            })
        
        return Response({
            'error': 'Invalid stage'
        }, status=status.HTTP_400_BAD_REQUEST)

# Dashboard and Analytics Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """
    Get dashboard statistics
    """
    # Marketing stats
    total_leads = Lead.objects.count()
    converted_leads = Lead.objects.filter(status='converted').count()
    active_campaigns = Campaign.objects.filter(status='active').count()

    # ERP stats
    total_products = Product.objects.filter(is_active=True).count()
    low_stock_items = Inventory.objects.filter(quantity__lte=models.F('reorder_level')).count()
    total_orders = Order.objects.count()

    # Support stats
    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.filter(status__in=['open', 'in_progress']).count()
    high_priority_tickets = Ticket.objects.filter(priority__in=['high', 'urgent']).count()

    # CRM stats
    total_customers = CRMCustomer.objects.count()
    total_interactions = Interaction.objects.count()
    total_deals = Deal.objects.count()

    return Response({
        'marketing': {
            'total_leads': total_leads,
            'converted_leads': converted_leads,
            'active_campaigns': active_campaigns,
            'conversion_rate': round((converted_leads / total_leads * 100) if total_leads > 0 else 0, 2)
        },
        'erp': {
            'total_products': total_products,
            'low_stock_items': low_stock_items,
            'total_orders': total_orders
        },
        'support': {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'high_priority_tickets': high_priority_tickets
        },
        'crm': {
            'total_customers': total_customers,
            'total_interactions': total_interactions,
            'total_deals': total_deals
        }
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_all(request):
    """
    Search across all systems
    """
    query = request.GET.get('q', '')
    
    if not query:
        return Response({'error': 'Search query is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    results = {}
    
    # Search in marketing
    marketing_leads = Lead.objects.filter(
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query) |
        Q(email__icontains=query) |
        Q(company__icontains=query)
    )[:10]
    results['leads'] = LeadSerializer(marketing_leads, many=True).data
    
    # Search in CRM
    crm_customers = CRMCustomer.objects.filter(
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query) |
        Q(email__icontains=query) |
        Q(company__icontains=query)
    )[:10]
    results['crm_customers'] = CRMCustomerSerializer(crm_customers, many=True).data
    
    # Search in support
    support_tickets = Ticket.objects.filter(
        Q(subject__icontains=query) |
        Q(customer_name__icontains=query) |
        Q(customer_email__icontains=query)
    )[:10]
    results['tickets'] = TicketSerializer(support_tickets, many=True).data
    
    # Search in knowledge base
    kb_articles = KnowledgeBaseArticle.objects.filter(
        Q(title__icontains=query) |
        Q(content__icontains=query) |
        Q(category__icontains=query)
    )[:10]
    results['articles'] = KnowledgeBaseArticleSerializer(kb_articles, many=True).data
    
    return Response(results)

# Health Check
@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    API health check
    """
    return Response({
        'status': 'healthy',
        'timestamp': timezone.now().isoformat(),
        'version': '1.0.0'
    })