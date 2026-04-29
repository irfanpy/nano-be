from django.urls import path
from .views import (
    PaymentHistoryView, CreatePaymentIntentView,
    ConfirmPaymentView, RefundView, StripeWebhookView,
)

urlpatterns = [
    path('history/',           PaymentHistoryView.as_view(),       name='payment-history'),
    path('intent/',            CreatePaymentIntentView.as_view(),  name='payment-intent'),
    path('webhook/',           StripeWebhookView.as_view(),        name='stripe-webhook'),
    path('<uuid:id>/confirm/', ConfirmPaymentView.as_view(),       name='payment-confirm'),
    path('<uuid:id>/refund/',  RefundView.as_view(),               name='payment-refund'),
]
