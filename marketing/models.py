from django.db import models
from django.contrib.auth.models import User

class Lead(models.Model):
    LEAD_STATUS = [
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('qualified', 'Qualified'),
        ('unqualified', 'Unqualified'),
        ('converted', 'Converted'),
    ]
    
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    company = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=LEAD_STATUS, default='new')
    source = models.CharField(max_length=200, blank=True)
    crm_contact_id = models.CharField(max_length=100, blank=True)  # CRM integration ID
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Campaign(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
    ], default='draft')
    target_audience = models.JSONField(default=dict)  # Segmentation criteria
    created_at = models.DateTimeField(auto_now_add=True)

class EmailTemplate(models.Model):
    name = models.CharField(max_length=200)
    subject = models.CharField(max_length=200)
    body = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

class EmailCampaign(models.Model):
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE)
    template = models.ForeignKey(EmailTemplate, on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
    ], default='scheduled')

class LeadActivity(models.Model):
    ACTIVITY_TYPES = [
        ('form_submit', 'Form Submission'),
        ('email_open', 'Email Open'),
        ('email_click', 'Email Click'),
        ('page_visit', 'Page Visit'),
        ('demo_request', 'Demo Request'),
    ]
    
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE)
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

class WebForm(models.Model):
    name = models.CharField(max_length=200)
    embed_code = models.CharField(max_length=50, unique=True)
    fields = models.JSONField(default=list)  # Form field definitions
    redirect_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)