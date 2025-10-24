# api/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from . import auth_views

# Create router and register all ViewSets
router = DefaultRouter()

# Marketing ViewSets
router.register(r'marketing/leads', views.LeadViewSet, basename='marketing-leads')
router.register(r'marketing/campaigns', views.CampaignViewSet, basename='marketing-campaigns')
router.register(r'marketing/webforms', views.WebFormViewSet, basename='marketing-webforms')

# ERP ViewSets
router.register(r'erp/products', views.ProductViewSet, basename='erp-products')
router.register(r'erp/inventory', views.InventoryViewSet, basename='erp-inventory')
router.register(r'erp/orders', views.OrderViewSet, basename='erp-orders')
router.register(r'erp/customers', views.ERPCustomerViewSet, basename='erp-customers')

# Support ViewSets
router.register(r'support/tickets', views.TicketViewSet, basename='support-tickets')
router.register(r'support/articles', views.KnowledgeBaseArticleViewSet, basename='support-articles')

# CRM ViewSets
router.register(r'crm/customers', views.CRMCustomerViewSet, basename='crm-customers')
router.register(r'crm/interactions', views.InteractionViewSet, basename='crm-interactions')
router.register(r'crm/deals', views.DealViewSet, basename='crm-deals')

urlpatterns = [
    # Router URLs (includes all ViewSet endpoints)
    path('', include(router.urls)),
    
    # Authentication endpoints
    path('auth/register/', auth_views.register_user, name='api-register'),
    path('auth/login/', auth_views.custom_login, name='api-login'),
    path('auth/logout/', auth_views.custom_logout, name='api-logout'),
    path('auth/profile/', auth_views.user_profile, name='api-profile'),
    path('auth/profile/update/', auth_views.update_profile, name='api-update-profile'),
    path('auth/change-password/', auth_views.change_password, name='api-change-password'),
    
    # Additional endpoints
    path('dashboard/stats/', views.dashboard_stats, name='api-dashboard-stats'),
    path('search/', views.search_all, name='api-search-all'),
    path('health/', views.health_check, name='api-health-check'),
    path('status/', auth_views.api_status, name='api-status'),
    
    # Include DRF auth URLs for browsable API
    path('auth/', include('rest_framework.urls')),
]