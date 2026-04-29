from django.urls import path
from .views import (
    ConversationListView, StartConversationView,
    MessageListView, SendMessageView, MarkConversationReadView,
)

urlpatterns = [
    path('conversations/',                        ConversationListView.as_view(),    name='conversation-list'),
    path('conversations/start/',                  StartConversationView.as_view(),   name='conversation-start'),
    path('conversations/<uuid:id>/messages/',     MessageListView.as_view(),         name='message-list'),
    path('conversations/<uuid:id>/messages/send/', SendMessageView.as_view(),        name='message-send'),
    path('conversations/<uuid:id>/read/',         MarkConversationReadView.as_view(), name='conversation-read'),
]
