from django.contrib import admin
from .models import Conversation, Message


class MessageInline(admin.TabularInline):
    model  = Message
    extra  = 0
    fields = ['sender', 'text', 'is_read', 'created_at']
    readonly_fields = ['created_at']


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display  = ['id', 'family', 'helper', 'last_message_at']
    inlines       = [MessageInline]
