from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from . import views
from .auth_views import register_user, custom_login

router = DefaultRouter()
router.register(r'customers', views.CustomerViewSet)
router.register(r'contacts', views.ContactPersonViewSet)
router.register(r'customer-notes', views.CustomerNoteViewSet)
router.register(r'interactions', views.InteractionViewSet)
router.register(r'deals', views.DealViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/token/', obtain_auth_token, name='api_token_auth'),
    path('auth/', include('rest_framework.urls')),  # For browsable API login
    path('auth/login/', custom_login, name='api_login'),
    path('auth/register/', register_user, name='api_register'),
]