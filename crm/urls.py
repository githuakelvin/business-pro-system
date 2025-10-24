"""crm URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from api.auth_views import register_user,custom_login
from django.shortcuts import redirect


# Swagger imports
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger schema configuration
schema_view = get_schema_view(
    openapi.Info(
        title="CRM System API",
        default_version='v1',
        description="Complete CRM System API Documentation",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="admin@crm.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('customers/', include('customers.urls')),
    path('interactions/', include('interactions.urls')),
    path('marketing/', include('marketing.urls')),  
    path('ERP/', include('ERP.urls')),
    path('support/', include('support.urls')),
    # API URLs
    path('api/v1/', include('api.urls')),
    path('account/', include('account.urls')), 
    # Authentication URLs
    #path('accounts/register/', auth_views.register_view(
     #   template_name='registration/register.html'
    #), name='register'),
    #path('accounts/register/', register_view, name='register'),
    #path('accounts/login/',auth_views.LoginView.as_view(), name="login"),
    #path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # API Documentation URLs
    re_path(r'^api/docs(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    
   # path('', RedirectView.as_view(pattern_name='interactions:dashboard')),
   # path('', RedirectView.as_view(url='account/login/'), name='login'),
   path('', lambda request: redirect('account:login')),
]

