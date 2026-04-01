import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message, MessageReaction, Notification
from django.contrib.auth.models import User
from channels.db import database_sync_to_async
from django.utils import timezone
from django.db.models import Q

# Simple AI Moderation Mock (Prohibited words)
BAD_WORDS = ['abuse', 'hate', 'badword1', 'badword2']

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'
        self.user = self.scope['user']

        if self.user.is_authenticated:
            await self.channel_layer.group_add(self.room_group_name, self.channel_name)
            # Create a separate group for user-specific notifications
            await self.channel_layer.group_add(f"user_{self.user.id}", self.channel_name)
            await self.accept()
            await self.update_online_status(True)

    async def disconnect(self, close_code):
        if self.user.is_authenticated:
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
            await self.channel_layer.group_discard(f"user_{self.user.id}", self.channel_name)
            await self.update_online_status(False)

    async def receive(self, text_data):
        data = json.loads(text_data)
        event_type = data.get('type')
        sender = self.scope['user']

        if not sender.is_authenticated: return

        if event_type == 'message':
            content = data['message']
            recipient_id = data['recipient_id']
            # AI Moderation Check
            is_flagged = any(word in content.lower() for word in BAD_WORDS)
            
            msg = await self.save_message(sender, recipient_id, content, is_flagged)
            
            # Send message event
            await self.channel_layer.group_send(self.room_group_name, {
                'type': 'chat_message', 'message': content, 'message_id': msg.id,
                'sender': sender.username, 'timestamp': timezone.now().strftime('%H:%M'),
                'is_flagged': is_flagged
            })
            
            # Trigger notification for recipient
            await self.channel_layer.group_send(f"user_{recipient_id}", {
                'type': 'new_notification', 'sender': sender.username, 'content': content[:30]
            })

        elif event_type == 'delete':
            msg_id = data['message_id']
            delete_mode = data.get('mode', 'for_me') # 'for_me' or 'for_everyone'
            await self.delete_message_logic(sender, msg_id, delete_mode)
            
            if delete_mode == 'for_everyone':
                await self.channel_layer.group_send(self.room_group_name, {
                    'type': 'message_deleted', 'message_id': msg_id
                })
            elif delete_mode == 'for_me':
                await self.send(text_data=json.dumps({
                    'type': 'delete', 'message_id': msg_id
                }))

        elif event_type == 'clear_chat':
            recipient_id = data['recipient_id']
            await self.clear_chat_logic(sender, recipient_id)
            await self.send(text_data=json.dumps({
                'type': 'chat_cleared'
            }))

        elif event_type == 'pin':
            msg_id = data['message_id']
            pinned = await self.toggle_pin(msg_id)
            await self.channel_layer.group_send(self.room_group_name, {
                'type': 'message_pinned', 'message_id': msg_id, 'is_pinned': pinned
            })

        elif event_type == 'typing':
            await self.channel_layer.group_send(self.room_group_name, {
                'type': 'user_typing', 'sender': sender.username, 'typing': data['typing']
            })

    # Event Handlers
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message', 'message': event['message'], 'message_id': event['message_id'],
            'sender': event['sender'], 'timestamp': event['timestamp'], 'is_flagged': event['is_flagged'],
            'is_me': event['sender'] == self.scope['user'].username,
            'attachment': event.get('attachment_url', None)
        }))

    async def message_deleted(self, event):
        await self.send(text_data=json.dumps({
            'type': 'delete', 'message_id': event['message_id']
        }))

    async def message_pinned(self, event):
        await self.send(text_data=json.dumps({
            'type': 'pin', 'message_id': event['message_id'], 'is_pinned': event['is_pinned']
        }))

    async def new_notification(self, event):
        # We don't send notification to the person who sent the message
        if event['sender'] != self.scope['user'].username:
            await self.send(text_data=json.dumps({
                'type': 'notification', 'sender': event['sender'], 'content': event['content']
            }))

    async def user_typing(self, event):
        if event['sender'] != self.scope['user'].username:
            await self.send(text_data=json.dumps({
                'type': 'typing', 'sender': event['sender'], 'typing': event['typing']
            }))

    # Database Logic
    @database_sync_to_async
    def save_message(self, sender, recipient_id, content, is_flagged):
        recipient = User.objects.get(id=recipient_id)
        msg = Message.objects.create(sender=sender, recipient=recipient, content=content, is_flagged=is_flagged)
        Notification.objects.create(user=recipient, message=msg)
        return msg

    @database_sync_to_async
    def delete_message_logic(self, user, msg_id, mode):
        msg = Message.objects.get(id=msg_id)
        if mode == 'for_me':
            msg.deleted_by.add(user)
        elif mode == 'for_everyone' and msg.sender == user:
            msg.is_deleted_for_everyone = True
            msg.save()

    @database_sync_to_async
    def clear_chat_logic(self, user, recipient_id):
        messages = Message.objects.filter(
            Q(sender=user, recipient_id=recipient_id) | Q(sender_id=recipient_id, recipient=user)
        )
        for msg in messages:
            msg.deleted_by.add(user)

    @database_sync_to_async
    def toggle_pin(self, msg_id):
        msg = Message.objects.get(id=msg_id)
        msg.is_pinned = not msg.is_pinned
        msg.save()
        return msg.is_pinned

    @database_sync_to_async
    def update_online_status(self, is_online):
        from accounts.models import Profile
        try:
            profile = self.user.profile
            profile.is_online = is_online
            profile.last_seen = timezone.now()
            profile.save()
        except: pass
