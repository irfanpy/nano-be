import uuid
from django.db import models
from django.conf import settings


class Conversation(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    family       = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='conversations_as_family', limit_choices_to={'role': 'family'},
    )
    helper       = models.ForeignKey(
        'helpers.HelperProfile', on_delete=models.CASCADE, related_name='conversations',
    )
    last_message = models.TextField(blank=True)
    last_message_at = models.DateTimeField(null=True, blank=True)
    unread_family  = models.PositiveIntegerField(default=0)
    unread_helper  = models.PositiveIntegerField(default=0)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'conversations'
        unique_together = [['family', 'helper']]
        ordering = ['-last_message_at']

    def __str__(self):
        return f'Chat: {self.family} ↔ {self.helper}'


class Message(models.Model):
    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    text         = models.TextField()
    is_read      = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'messages'
        ordering = ['created_at']

    def __str__(self):
        return f'Message from {self.sender} at {self.created_at}'
