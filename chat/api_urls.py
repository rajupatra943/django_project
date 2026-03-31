from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import MessageViewSet

router = DefaultRouter()
router.register(r'messages', MessageViewSet, basename='message')

urlpatterns = [
    path('', include(router.urls)),
]
