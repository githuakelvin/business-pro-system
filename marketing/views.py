from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.contrib import messages
from django.utils import timezone
import json
from django.db.models import Q
from .models import Lead, WebForm, LeadActivity, Campaign, EmailTemplate, EmailCampaign
from .services import CRMIntegrationService

@login_required
def dashboard(request):
    """Marketing Dashboard View"""
    leads = Lead.objects.all().order_by('-created_at')
    campaigns = Campaign.objects.all()
    
    # Calculate some statistics
    total_leads = leads.count()
    converted_leads = leads.filter(status='converted').count()
    active_campaigns = campaigns.filter(status='active').count()
    
    # Calculate form submissions today
    today = timezone.now().date()
    form_submissions_today = LeadActivity.objects.filter(
        activity_type='form_submit',
        created_at__date=today
    ).count()
    
    context = {
        'leads': leads,
        'campaigns': campaigns,
        'total_leads': total_leads,
        'converted_leads': converted_leads,
        'active_campaigns': active_campaigns,
        'form_submissions_today': form_submissions_today,
        'recent_leads': leads[:10],
        'active_campaigns_list': campaigns.filter(status='active')[:5],
    }
    return render(request, 'marketing/dashboard.html', context)

@login_required
def leads_list(request):
    """List all leads"""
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
    
    context = {
        'leads': leads,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'marketing/leads_list.html', context)

@login_required
def lead_detail(request, lead_id):
    """View lead details"""
    lead = get_object_or_404(Lead, id=lead_id)
    activities = LeadActivity.objects.filter(lead=lead).order_by('-created_at')
    
    context = {
        'lead': lead,
        'activities': activities,
    }
    return render(request, 'marketing/lead_detail.html', context)

@login_required
def campaigns_list(request):
    """List all campaigns"""
    campaigns = Campaign.objects.all().order_by('-created_at')
    return render(request, 'marketing/campaigns_list.html', {'campaigns': campaigns})

@login_required
def campaign_create(request):
    """Create a new campaign"""
    if request.method == 'POST':
        try:
            campaign = Campaign.objects.create(
                name=request.POST.get('name'),
                description=request.POST.get('description', ''),
                status=request.POST.get('status', 'draft'),
                target_audience=json.loads(request.POST.get('target_audience', '{}'))
            )
            messages.success(request, f'Campaign "{campaign.name}" created successfully!')
            return redirect('marketing:campaign_detail', campaign_id=campaign.id)
        except Exception as e:
            messages.error(request, f'Error creating campaign: {str(e)}')
    
    return render(request, 'marketing/campaign_create.html')

@login_required
def campaign_detail(request, campaign_id):
    """View campaign details"""
    campaign = get_object_or_404(Campaign, id=campaign_id)
    return render(request, 'marketing/campaign_detail.html', {'campaign': campaign})

@login_required
def forms_list(request):
    """List all web forms"""
    forms = WebForm.objects.all().order_by('-created_at')
    return render(request, 'marketing/forms_list.html', {'forms': forms})

@login_required
def form_create(request):
    """Create a new web form"""
    if request.method == 'POST':
        try:
            form = WebForm.objects.create(
                name=request.POST.get('name'),
                fields=json.loads(request.POST.get('fields', '[]')),
                redirect_url=request.POST.get('redirect_url', ''),
                is_active=request.POST.get('is_active') == 'on'
            )
            messages.success(request, f'Form "{form.name}" created successfully!')
            return redirect('marketing:forms_list')
        except Exception as e:
            messages.error(request, f'Error creating form: {str(e)}')
    
    return render(request, 'marketing/form_create.html')

@csrf_exempt
@require_POST
def web_form_submission(request, embed_code):
    """Handle web form submissions from external sites"""
    form = get_object_or_404(WebForm, embed_code=embed_code, is_active=True)
    
    try:
        data = json.loads(request.body)
        
        # Create or update lead
        lead, created = Lead.objects.get_or_create(
            email=data['email'],
            defaults={
                'first_name': data.get('first_name', ''),
                'last_name': data.get('last_name', ''),
                'company': data.get('company', ''),
                'phone': data.get('phone', ''),
                'source': form.name
            }
        )
        
        # Integrate with CRM
        crm_service = CRMIntegrationService()
        if created and not lead.crm_contact_id:
            crm_contact_id = crm_service.create_contact({
                'email': lead.email,
                'first_name': lead.first_name,
                'last_name': lead.last_name,
                'company': lead.company,
                'phone': lead.phone
            })
            if crm_contact_id:
                lead.crm_contact_id = crm_contact_id
                lead.save()
        
        # Log activity
        LeadActivity.objects.create(
            lead=lead,
            activity_type='form_submit',
            details={'form_name': form.name, 'data': data}
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Form submitted successfully',
            'redirect_url': form.redirect_url
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)

@require_GET
def track_email_open(request, lead_id):
    """Track email opens with a tracking pixel"""
    lead = get_object_or_404(Lead, id=lead_id)
    
    LeadActivity.objects.create(
        lead=lead,
        activity_type='email_open',
        details={'user_agent': request.META.get('HTTP_USER_AGENT', '')}
    )
    
    # Return transparent 1x1 pixel
    pixel = b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00\x21\xf9\x04\x01\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
    return HttpResponse(pixel, content_type='image/gif')

@require_GET
def track_email_click(request, lead_id, link_type):
    """Track email link clicks"""
    lead = get_object_or_404(Lead, id=lead_id)
    
    LeadActivity.objects.create(
        lead=lead,
        activity_type='email_click',
        details={'link_type': link_type, 'user_agent': request.META.get('HTTP_USER_AGENT', '')}
    )
    
    # Redirect to appropriate URL based on link_type
    redirect_urls = {
        'website': '/',
        'pricing': '/pricing',
        'demo': '/demo',
    }
    return redirect(redirect_urls.get(link_type, '/'))

# API Views
@require_GET
def api_leads(request):
    """API endpoint to get leads data"""
    leads = Lead.objects.all().order_by('-created_at')
    leads_data = [
        {
            'id': lead.id,
            'email': lead.email,
            'first_name': lead.first_name,
            'last_name': lead.last_name,
            'status': lead.status,
            'source': lead.source,
            'created_at': lead.created_at.isoformat(),
        }
        for lead in leads
    ]
    return JsonResponse({'leads': leads_data})

@require_GET
def api_campaigns(request):
    """API endpoint to get campaigns data"""
    campaigns = Campaign.objects.all().order_by('-created_at')
    campaigns_data = [
        {
            'id': campaign.id,
            'name': campaign.name,
            'status': campaign.status,
            'created_at': campaign.created_at.isoformat(),
        }
        for campaign in campaigns
    ]
    return JsonResponse({'campaigns': campaigns_data})

@csrf_exempt
@require_POST
def qualify_lead(request, lead_id):
    """API endpoint to qualify a lead"""
    try:
        lead = get_object_or_404(Lead, id=lead_id)
        lead.status = 'qualified'
        lead.save()
        
        # Notify CRM
        if lead.crm_contact_id:
            crm_service = CRMIntegrationService()
            crm_service.assign_to_sales_rep(lead.crm_contact_id)
        
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@csrf_exempt
@require_POST
def convert_lead(request, lead_id):
    """API endpoint to convert a lead to customer"""
    try:
        lead = get_object_or_404(Lead, id=lead_id)
        lead.status = 'converted'
        lead.save()
        
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
    
    # Add these imports at the top if missing
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny

# Add these API views
@api_view(['GET'])
def api_leads(request):
    """API endpoint to get all leads"""
    leads = Lead.objects.all().order_by('-created_at')
    leads_data = [
        {
            'id': lead.id,
            'email': lead.email,
            'first_name': lead.first_name,
            'last_name': lead.last_name,
            'status': lead.status,
            'source': lead.source,
            'company': lead.company,
            'phone': lead.phone,
            'crm_contact_id': lead.crm_contact_id,
            'created_at': lead.created_at.isoformat(),
        }
        for lead in leads
    ]
    return JsonResponse({'leads': leads_data, 'count': len(leads_data)})

@api_view(['GET'])
def api_campaigns(request):
    """API endpoint to get all campaigns"""
    campaigns = Campaign.objects.all().order_by('-created_at')
    campaigns_data = [
        {
            'id': campaign.id,
            'name': campaign.name,
            'description': campaign.description,
            'status': campaign.status,
            'target_audience': campaign.target_audience,
            'created_at': campaign.created_at.isoformat(),
        }
        for campaign in campaigns
    ]
    return JsonResponse({'campaigns': campaigns_data, 'count': len(campaigns_data)})