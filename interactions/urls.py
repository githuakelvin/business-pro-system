from django.urls import path
from . import views

app_name = 'interactions'

urlpatterns = [
    # Interaction URLs
    path('', views.interaction_list, name='interaction_list'),
    path('create/', views.interaction_create, name='interaction_create'),
    path('create/<uuid:customer_id>/', views.interaction_create, name='interaction_create_for_customer'),  # CHANGE TO uuid
    path('<uuid:pk>/', views.interaction_detail, name='interaction_detail'),
    path('<uuid:pk>/update/', views.interaction_update, name='interaction_update'),
    path('<uuid:pk>/delete/', views.interaction_delete, name='interaction_delete'),
    
    # Deal URLs
    path('deals/', views.deal_list, name='deal_list'),
    path('deals/create/', views.deal_create, name='deal_create'),
    path('deals/create/<uuid:customer_id>/', views.deal_create, name='deal_create_for_customer'),  # CHANGE TO uuid
    path('deals/<uuid:pk>/', views.deal_detail, name='deal_detail'),
    path('deals/<uuid:pk>/update/', views.deal_update, name='deal_update'),
    path('deals/<uuid:pk>/delete/', views.deal_delete, name='deal_delete'),
    
    # Dashboard and Reports
    path('dashboard/', views.dashboard, name='dashboard'),
    path('reports/interactions/', views.interaction_reports, name='interaction_reports'),
    path('reports/deals/', views.deal_reports, name='deal_reports'),
]