from django.urls import path
from . import views

app_name = 'administration'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('users/', views.user_management, name='user_management'),
    path('users/<int:user_id>/', views.user_detail, name='user_detail'),
    path('users/<int:user_id>/ban/', views.user_ban, name='user_ban'),
    path('users/<int:user_id>/unban/', views.user_unban, name='user_unban'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    
    path('chat/messages/', views.chat_management, name='chat_management'),
    path('chat/messages/<int:message_id>/delete/', views.message_delete, name='message_delete'),
    path('chat/history/', views.chat_history, name='chat_history'),
    
    path('reports/', views.reports_list, name='reports_list'),
    path('reports/<int:report_id>/action/', views.report_action, name='report_action'),
    
    path('analytics/', views.analytics, name='analytics'),
    path('settings/', views.site_settings, name='site_settings'),
    
    path('maintenance/cleanup/', views.cleanup_tools, name='cleanup_tools'),
    path('maintenance/export-users/', views.export_users_csv, name='export_users_csv'),
]
