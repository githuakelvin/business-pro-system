from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta

from customers.models import Customer, ContactPerson, CustomerNote
from interactions.models import Interaction, Deal
from .serializers import (
    CustomerSerializer, ContactPersonSerializer, CustomerNoteSerializer,
    InteractionSerializer, DealSerializer, CustomerStatsSerializer,
    InteractionStatsSerializer, DealStatsSerializer
)

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.filter(is_archived=False)
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['customer_type', 'industry', 'source', 'assigned_to']
    search_fields = ['name', 'email', 'company', 'tags']
    ordering_fields = ['name', 'company', 'created_at', 'last_contacted']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        stats = {
            'total_customers': Customer.objects.filter(is_archived=False).count(),
            'leads': Customer.objects.filter(customer_type='lead', is_archived=False).count(),
            'prospects': Customer.objects.filter(customer_type='prospect', is_archived=False).count(),
            'active_customers': Customer.objects.filter(customer_type='active', is_archived=False).count(),
            'vip_customers': Customer.objects.filter(customer_type='vip', is_archived=False).count(),
            'inactive_customers': Customer.objects.filter(customer_type='inactive', is_archived=False).count(),
        }
        serializer = CustomerStatsSerializer(stats)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def update_last_contacted(self, request, pk=None):
        customer = self.get_object()
        customer.last_contacted = timezone.now()
        customer.save()
        return Response({'status': 'last contacted date updated'})

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        customer = self.get_object()
        customer.is_archived = True
        customer.save()
        return Response({'status': 'customer archived'})

class ContactPersonViewSet(viewsets.ModelViewSet):
    queryset = ContactPerson.objects.all()
    serializer_class = ContactPersonSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['customer', 'is_primary', 'department']
    search_fields = ['name', 'email', 'position']

class CustomerNoteViewSet(viewsets.ModelViewSet):
    queryset = CustomerNote.objects.all()
    serializer_class = CustomerNoteSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['customer', 'priority', 'is_important']
    ordering_fields = ['created_at', 'priority']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class InteractionViewSet(viewsets.ModelViewSet):
    queryset = Interaction.objects.all()
    serializer_class = InteractionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['customer', 'interaction_type', 'created_by']
    search_fields = ['subject', 'notes', 'customer__name']
    ordering_fields = ['interaction_date', 'created_at']
    ordering = ['-interaction_date']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        interactions = Interaction.objects.all()
        
        # Apply filters from request
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        interaction_type = request.GET.get('interaction_type')
        
        if date_from:
            interactions = interactions.filter(interaction_date__gte=date_from)
        if date_to:
            interactions = interactions.filter(interaction_date__lte=date_to)
        if interaction_type:
            interactions = interactions.filter(interaction_type=interaction_type)

        stats = {
            'total_interactions': interactions.count(),
            'unique_customers': interactions.values('customer').distinct().count(),
            'unique_users': interactions.values('created_by').distinct().count(),
            'this_month_count': interactions.filter(
                interaction_date__month=timezone.now().month,
                interaction_date__year=timezone.now().year
            ).count(),
            'by_type': dict(interactions.values_list('interaction_type').annotate(count=Count('id')))
        }
        serializer = InteractionStatsSerializer(stats)
        return Response(serializer.data)

class DealViewSet(viewsets.ModelViewSet):
    queryset = Deal.objects.all()
    serializer_class = DealSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['customer', 'status', 'created_by']
    search_fields = ['title', 'customer__name']
    ordering_fields = ['created_at', 'expected_close_date', 'value']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        deals = Deal.objects.all()
        
        # Apply filters from request
        status = request.GET.get('status')
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        
        if status:
            deals = deals.filter(status=status)
        if date_from:
            deals = deals.filter(created_at__gte=date_from)
        if date_to:
            deals = deals.filter(created_at__lte=date_to)

        total_value = deals.aggregate(Sum('value'))['value__sum'] or 0
        avg_deal_size = deals.aggregate(Avg('value'))['value__avg'] or 0
        won_deals = deals.filter(status='won').count()
        total_deals = deals.count()
        win_rate = (won_deals / total_deals * 100) if total_deals > 0 else 0

        stats = {
            'total_deals': total_deals,
            'total_value': total_value,
            'avg_deal_size': avg_deal_size,
            'win_rate': win_rate,
            'by_status': dict(deals.values_list('status').annotate(count=Count('id')))
        }
        serializer = DealStatsSerializer(stats)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        deal = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Deal.STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        deal.status = new_status
        deal.save()
        
        return Response({'status': 'deal status updated'})