from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.helpers.models import HelperProfile
from .models import Conversation, Message
from .serializers import (
    ConversationSerializer, MessageSerializer, StartConversationSerializer,
)


class ConversationListView(generics.ListAPIView):
    """GET /api/chat/conversations/"""
    serializer_class   = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'family':
            return Conversation.objects.filter(family=user).select_related('helper__user')
        if user.role == 'helper':
            return Conversation.objects.filter(helper=user.helper_profile).select_related('family')
        return Conversation.objects.all()


class StartConversationView(APIView):
    """POST /api/chat/conversations/  — family starts a new chat"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role != 'family':
            return Response({'detail': 'Only families can start conversations.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = StartConversationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            helper = HelperProfile.objects.get(id=serializer.validated_data['helper_id'])
        except HelperProfile.DoesNotExist:
            return Response({'detail': 'Helper not found.'}, status=status.HTTP_404_NOT_FOUND)

        convo, _ = Conversation.objects.get_or_create(family=request.user, helper=helper)
        return Response(ConversationSerializer(convo).data, status=status.HTTP_201_CREATED)


class MessageListView(generics.ListAPIView):
    """GET /api/chat/conversations/<id>/messages/"""
    serializer_class   = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Message.objects.filter(
            conversation_id=self.kwargs['id']
        ).select_related('sender')


class SendMessageView(generics.CreateAPIView):
    """POST /api/chat/conversations/<id>/messages/"""
    serializer_class   = MessageSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        convo = Conversation.objects.get(id=self.kwargs['id'])
        msg   = serializer.save(sender=self.request.user, conversation=convo)

        # Update conversation last_message
        convo.last_message    = msg.text[:100]
        convo.last_message_at = timezone.now()
        user = self.request.user
        if user.role == 'family':
            convo.unread_helper += 1
        else:
            convo.unread_family += 1
        convo.save()


class MarkConversationReadView(APIView):
    """PATCH /api/chat/conversations/<id>/read/"""
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        try:
            convo = Conversation.objects.get(id=id)
        except Conversation.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if user.role == 'family':
            convo.unread_family = 0
            Message.objects.filter(conversation=convo, is_read=False).exclude(sender=user).update(is_read=True)
        else:
            convo.unread_helper = 0
            Message.objects.filter(conversation=convo, is_read=False).exclude(sender=user).update(is_read=True)
        convo.save()
        return Response({'detail': 'Marked as read.'})
