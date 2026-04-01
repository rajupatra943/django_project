from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('with/<str:username>/', views.chat_with_user, name='chat_with_user'),
    path('api/messages/<str:username>/', views.api_get_messages, name='api_get_messages'),
    path('api/upload/', views.upload_file, name='upload_file'),
    path('api/search_users/', views.api_search_users, name='api_search_users'),
]
