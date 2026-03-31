from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import UserViewSet, RegisterAPIView, LoginAPIView

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterAPIView.as_view(), name='api_register'),
    path('login/', LoginAPIView.as_view(), name='api_login'),
]
