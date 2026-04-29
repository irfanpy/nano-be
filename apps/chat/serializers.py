from rest_framework import serializers
from apps.users.serializers import UserSerializer
from apps.helpers.serializers import HelperListSerializer
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    sender_detail = UserSerializer(source='sender', read_only=True)

    class Meta:
        model  = Message
        fields = ['id', 'sender', 'sender_detail', 'text', 'is_read', 'created_at']
        read_only_fields = ['id', 'sender', 'is_read', 'created_at']


class ConversationSerializer(serializers.ModelSerializer):
    family_detail = UserSerializer(source='family',   read_only=True)
    helper_detail = HelperListSerializer(source='helper', read_only=True)

    class Meta:
        model  = Conversation
        fields = [
            'id', 'family', 'family_detail', 'helper', 'helper_detail',
            'last_message', 'last_message_at',
            'unread_family', 'unread_helper',
            'created_at',
        ]
        read_only_fields = ['id', 'last_message', 'last_message_at',
                            'unread_family', 'unread_helper', 'created_at']


class StartConversationSerializer(serializers.Serializer):
    helper_id = serializers.UUIDField()
