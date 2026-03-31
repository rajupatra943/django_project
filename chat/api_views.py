from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Message
from .serializers import MessageSerializer
from django.db.models import Q

class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        target_user_id = self.request.query_params.get('recipient_id')
        if target_user_id:
            return Message.objects.filter(
                (Q(sender=self.request.user) & Q(recipient_id=target_user_id)) |
                (Q(sender_id=target_user_id) & Q(recipient=self.request.user))
            ).order_by('timestamp')
        return Message.objects.filter(Q(sender=self.request.user) | Q(recipient=self.request.user)).order_by('-timestamp')

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)
