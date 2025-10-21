from django.urls import path
from . import views

app_name = 'customers'

urlpatterns = [
    path('', views.customer_list, name='customer_list'),
    path('dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('create/', views.customer_create, name='customer_create'),
    path('<uuid:pk>/', views.customer_detail, name='customer_detail'),
    path('<uuid:pk>/update/', views.customer_update, name='customer_update'),
    path('<uuid:pk>/delete/', views.customer_delete, name='customer_delete'),
    path('<uuid:pk>/update-contact/', views.update_last_contacted, name='update_last_contacted'),
    
    # AJAX endpoints
    path('api/stats/', views.get_customer_stats, name='customer_stats'),
]