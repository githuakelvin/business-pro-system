# marketing/views_api.py
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
import json
from ..models import Lead, Campaign, WebForm, LeadActivity
from ..serializers import LeadSerializer, CampaignSerializer, WebFormSerializer
from ..services import CRMIntegrationService
from django.db.models import Q

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def lead_list(request):
    """Get all leads with filtering"""
    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('q', '')
    
    leads = Lead.objects.all().order_by('-created_at')
    
    if status_filter:
        leads = leads.filter(status=status_filter)
    
    if search_query:
        leads = leads.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(company__icontains=search_query)
        )
    
    serializer = LeadSerializer(leads, many=True)
    return Response({
        'leads': serializer.data,
        'count': leads.count()
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def lead_detail(request, lead_id):
    """Get specific lead details"""
    lead = get_object_or_404(Lead, id=lead_id)
    serializer = LeadSerializer(lead)
    
    # Get lead activities
    activities = LeadActivity.objects.filter(lead=lead).order_by('-created_at')
    activity_data = [
        {
            'id': activity.id,
            'activity_type': activity.activity_type,
            'details': activity.details,
            'created_at': activity.created_at.isoformat()
        }
        for activity in activities
    ]
    
    return Response({
        'lead': serializer.data,
        'activities': activity_data,
        'activities_count': len(activity_data)
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def qualify_lead(request, lead_id):
    """Qualify a lead"""
    lead = get_object_or_404(Lead, id=lead_id)
    
    if lead.status != 'qualified':
        lead.status = 'qualified'
        lead.save()
        
        # Notify CRM
        if lead.crm_contact_id:
            crm_service = CRMIntegrationService()
            crm_service.assign_to_sales_rep(lead.crm_contact_id)
        
        serializer = LeadSerializer(lead)
        return Response({
            'lead': serializer.data,
            'message': 'Lead qualified successfully'
        })
    
    return Response({
        'message': 'Lead is already qualified'
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def campaign_list(request):
    """Get all campaigns"""
    campaigns = Campaign.objects.all().order_by('-created_at')
    serializer = CampaignSerializer(campaigns, many=True)
    return Response({
        'campaigns': serializer.data,
        'count': campaigns.count()
    })

# ... similar implementations for other marketing endpoints