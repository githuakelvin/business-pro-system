from django.urls import path
from . import views

app_name = 'support'

urlpatterns = [
    path('', views.support_dashboard, name='dashboard'),
    path('tickets/', views.tickets_list, name='tickets_list'),
    path('tickets/create/', views.ticket_create, name='ticket_create'),
    path('tickets/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('knowledge-base/', views.knowledge_base, name='knowledge_base'),
    path('knowledge-base/create/', views.article_create, name='article_create'),
    path('knowledge-base/<int:article_id>/', views.article_detail, name='article_detail'),
    
    # API Endpoints
    path('api/customer/<str:crm_contact_id>/', views.customer_profile, name='api_customer_profile'),
    path('api/tickets/create/', views.create_ticket, name='api_create_ticket'),
    path('api/knowledge-base/search/', views.knowledge_base_search, name='api_kb_search'),
    path('api/tickets/<int:ticket_id>/add-note/', views.add_ticket_note, name='api_add_note'),
    path('api/tickets/<int:ticket_id>/update-status/', views.update_ticket_status, name='api_update_status'),
]