import csv
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import models
from django.db.models import Count, Sum, Q
from django.http import HttpResponse
from .models import SiteSettings, Report, AdminNotification, ModerationLog
from chat.models import Message
from accounts.models import Profile

def is_staff_check(user):
    return user.is_staff

@user_passes_test(is_staff_check)
def dashboard(request):
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    online_users = Profile.objects.filter(is_online=True).count()
    total_messages = Message.objects.count()
    
    recent_registrations = User.objects.order_by('-date_joined')[:5]
    recent_reports = Report.objects.filter(status='pending').order_by('-created_at')[:5]
    recent_notifications = AdminNotification.objects.filter(is_read=False).order_by('-created_at')[:5]
    
    # Message activity chart data (last 7 days)
    seven_days_ago = timezone.now() - timezone.timedelta(days=7)
    daily_messages = Message.objects.filter(timestamp__gte=seven_days_ago).extra(
        select={'day': "date(timestamp)"}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    labels = [d['day'].strftime('%M %d') if hasattr(d['day'], 'strftime') else str(d['day']) for d in daily_messages]
    counts = [d['count'] for d in daily_messages]
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'online_users': online_users,
        'total_messages': total_messages,
        'recent_registrations': recent_registrations,
        'recent_reports': recent_reports,
        'recent_notifications': recent_notifications,
        'daily_messages': daily_messages,
        'labels_json': json.dumps(labels),
        'counts_json': json.dumps(counts),
    }
    return render(request, 'administration/dashboard.html', context)

@user_passes_test(is_staff_check)
def user_management(request):
    search_query = request.GET.get('search', '')
    if search_query:
        users = User.objects.filter(
            Q(username__icontains=search_query) | 
            Q(email__icontains=search_query)
        ).select_related('profile')
    else:
        users = User.objects.all().select_related('profile')
    
    context = {'users': users, 'search_query': search_query}
    return render(request, 'administration/user_management.html', context)

@user_passes_test(is_staff_check)
def user_detail(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    return render(request, 'administration/user_detail.html', {'user_obj': user_obj})

@user_passes_test(is_staff_check)
def user_ban(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    reason = request.POST.get('reason', 'Violation of terms')
    user_obj.profile.is_banned = True
    user_obj.profile.ban_reason = reason
    user_obj.profile.save()
    
    ModerationLog.objects.create(
        admin=request.user,
        action="Banned User",
        target_user=user_obj,
        details=f"Banned for: {reason}"
    )
    return redirect('administration:user_detail', user_id=user_id)

@user_passes_test(is_staff_check)
def user_unban(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    user_obj.profile.is_banned = False
    user_obj.profile.save()
    
    ModerationLog.objects.create(
        admin=request.user,
        action="Unbanned User",
        target_user=user_obj,
        details="Unbanned"
    )
    return redirect('administration:user_detail', user_id=user_id)

@user_passes_test(is_staff_check)
def user_delete(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    user_obj.delete()
    return redirect('administration:user_management')

@user_passes_test(is_staff_check)
def chat_management(request):
    search_query = request.GET.get('search', '')
    if search_query:
        messages = Message.objects.filter(content__icontains=search_query).order_by('-timestamp')
    else:
        messages = Message.objects.all().order_by('-timestamp')
    
    return render(request, 'administration/chat_management.html', {'messages': messages, 'search_query': search_query})

@user_passes_test(is_staff_check)
def message_delete(request, message_id):
    msg = get_object_or_404(Message, id=message_id)
    msg.delete()
    return redirect('administration:chat_management')

@user_passes_test(is_staff_check)
def reports_list(request):
    reports = Report.objects.all().order_by('-created_at')
    return render(request, 'administration/reports_list.html', {'reports': reports})

@user_passes_test(is_staff_check)
def report_action(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    action = request.POST.get('action')
    if action == 'dismiss':
        report.status = 'dismissed'
    elif action == 'reviewed':
        report.status = 'reviewed'
    report.save()
    return redirect('administration:reports_list')

@user_passes_test(is_staff_check)
def site_settings(request):
    settings_obj, created = SiteSettings.objects.get_or_create(id=1)
    if request.method == 'POST':
        settings_obj.site_name = request.POST.get('site_name')
        settings_obj.registrations_enabled = 'registrations_enabled' in request.POST
        settings_obj.chat_rules = request.POST.get('chat_rules')
        settings_obj.ai_moderation_enabled = 'ai_moderation_enabled' in request.POST
        settings_obj.save()
        return redirect('administration:site_settings')
    return render(request, 'administration/site_settings.html', {'settings': settings_obj})

@user_passes_test(is_staff_check)
def export_users_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="users.csv"'
    writer = csv.writer(response)
    writer.writerow(['Username', 'Email', 'Date Joined', 'Active', 'Banned'])
    users = User.objects.all().select_related('profile')
    for user in users:
        writer.writerow([user.username, user.email, user.date_joined, user.is_active, user.profile.is_banned])
    return response

@user_passes_test(is_staff_check)
def analytics(request):
    # Daily Active Users (DAU) - users who logged in or were seen today
    today = timezone.now().date()
    dau = Profile.objects.filter(last_seen__date=today).count()
    
    # Message counts per day for the last month
    one_month_ago = timezone.now() - timezone.timedelta(days=30)
    msg_stats = Message.objects.filter(timestamp__gte=one_month_ago).extra(
        select={'day': "date(timestamp)"}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    # New registrations per day
    reg_stats = User.objects.filter(date_joined__gte=one_month_ago).extra(
        select={'day': "date(date_joined)"}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    msg_labels = [d['day'].strftime('%M %d') if hasattr(d['day'], 'strftime') else str(d['day']) for d in msg_stats]
    msg_data = [d['count'] for d in msg_stats]
    
    reg_labels = [d['day'].strftime('%M %d') if hasattr(d['day'], 'strftime') else str(d['day']) for d in reg_stats]
    reg_data = [d['count'] for d in reg_stats]
    
    context = {
        'dau': dau,
        'msg_stats': msg_stats,
        'reg_stats': reg_stats,
        'msg_labels_json': json.dumps(msg_labels),
        'msg_data_json': json.dumps(msg_data),
        'reg_labels_json': json.dumps(reg_labels),
        'reg_data_json': json.dumps(reg_data),
    }
    return render(request, 'administration/analytics.html', context)

@user_passes_test(is_staff_check)
def chat_history(request):
    user1_id = request.GET.get('user1')
    user2_id = request.GET.get('user2')
    messages = []
    if user1_id and user2_id:
        messages = Message.objects.filter(
            (Q(sender_id=user1_id) & Q(recipient_id=user2_id)) |
            (Q(sender_id=user2_id) & Q(recipient_id=user1_id))
        ).order_by('timestamp')
    
    users = User.objects.all()
    return render(request, 'administration/chat_history.html', {'messages': messages, 'users': users})

@user_passes_test(is_staff_check)
def cleanup_tools(request):
    # Placeholder for maintenance logic
    return render(request, 'administration/cleanup_tools.html')
