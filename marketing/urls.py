from django.urls import path
from . import views

app_name = 'marketing'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('leads/', views.leads_list, name='leads_list'),
    path('leads/<int:lead_id>/', views.lead_detail, name='lead_detail'),
    path('campaigns/', views.campaigns_list, name='campaigns_list'),
    path('campaigns/create/', views.campaign_create, name='campaign_create'),
    path('campaigns/<int:campaign_id>/', views.campaign_detail, name='campaign_detail'),
    path('forms/', views.forms_list, name='forms_list'),
    path('forms/create/', views.form_create, name='form_create'),
    path('form/submit/<str:embed_code>/', views.web_form_submission, name='web_form_submit'),
    path('email/track/open/<int:lead_id>/', views.track_email_open, name='track_email_open'),
    path('email/track/click/<int:lead_id>/<str:link_type>/', views.track_email_click, name='track_email_click'),
    path('api/leads/', views.api_leads, name='api_leads'),
    path('api/campaigns/', views.api_campaigns, name='api_campaigns'),
    path('api/leads/<int:lead_id>/qualify/', views.qualify_lead, name='api_qualify_lead'),
    path('api/leads/<int:lead_id>/convert/', views.convert_lead, name='api_convert_lead'),
]