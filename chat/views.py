from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Message, MessageReaction, Notification
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from django.core.paginator import Paginator

@login_required
def dashboard(request):
    available_users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/dashboard.html', {'available_users': available_users})

@login_required
def chat_with_user(request, username):
    target_user = get_object_or_404(User, username=username)
    # Filter messages that are not deleted for me
    messages = Message.objects.filter(
        (Q(sender=request.user) & Q(recipient=target_user)) |
        (Q(sender=target_user) & Q(recipient=request.user))
    ).exclude(deleted_by=request.user).order_by('timestamp')
    
    # Simple pagination (last 30 messages)
    paginator = Paginator(messages, 30)
    messages_page = paginator.get_page(paginator.num_pages)
    
    available_users = User.objects.exclude(id=request.user.id)
    
    return render(request, 'chat/dashboard.html', {
        'target_user': target_user,
        'messages': messages_page,
        'available_users': available_users
    })

@login_required
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        recipient_id = request.POST.get('recipient_id')
        recipient = get_object_or_404(User, id=recipient_id)
        msg = Message.objects.create(sender=request.user, recipient=recipient, attachment=request.FILES['file'])
        
        # Broadcast the new attachment in real-time
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        
        channel_layer = get_channel_layer()
        ids = sorted([request.user.id, recipient.id])
        room_group_name = f'chat_room_{ids[0]}_{ids[1]}'
        
        file_url = msg.attachment.url
        filename = msg.attachment.name.split('/')[-1]
        
        async_to_sync(channel_layer.group_send)(
            room_group_name,
            {
                'type': 'chat_message',
                'message': filename,
                'message_id': msg.id,
                'sender': request.user.username,
                'timestamp': msg.timestamp.strftime('%H:%M'),
                'is_flagged': False,
                'attachment_url': file_url
            }
        )
        return JsonResponse({'status': 'ok', 'message_id': msg.id, 'url': file_url, 'filename': filename})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def api_get_messages(request, username):
    target_user = get_object_or_404(User, username=username)
    page_number = request.GET.get('page', 1)
    # Search logic
    search_query = request.GET.get('q', '')

    messages_qs = Message.objects.filter(
        (Q(sender=request.user) & Q(recipient=target_user)) |
        (Q(sender=target_user) & Q(recipient=request.user))
    ).exclude(deleted_by=request.user).order_by('-timestamp')

    if search_query:
        messages_qs = messages_qs.filter(content__icontains=search_query)

    paginator = Paginator(messages_qs, 30)
    page = paginator.get_page(page_number)
    
    msgs_data = []
    for msg in sorted(page.object_list, key=lambda x: x.timestamp):
        msgs_data.append({
            'message_id': msg.id, 'content': msg.content, 'is_deleted': msg.is_deleted_for_everyone,
            'is_pinned': msg.is_pinned, 'is_flagged': msg.is_flagged,
            'attachment': msg.attachment.url if msg.attachment else None,
            'sender': msg.sender.username, 'timestamp': msg.timestamp.strftime('%H:%M'),
            'is_me': msg.sender == request.user,
            'reactions': list(msg.reactions.values('user__username', 'emoji'))
        })
    return JsonResponse({'messages': msgs_data, 'has_next': page.has_next()})

@login_required
def api_search_users(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse({'users': []})
    
    # Check if they match by startsWith or includes (we'll do icontains for flexibility)
    users = User.objects.filter(username__icontains=query).exclude(id=request.user.id)[:15]
    data = [{'username': u.username, 'id': u.id, 'initial': (u.username[0].upper() if u.username else '?')} for u in users]
    return JsonResponse({'users': data})
