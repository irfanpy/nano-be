from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display  = ['id', 'payer', 'amount', 'currency', 'status', 'payment_type', 'created_at']
    list_filter   = ['status', 'payment_type', 'currency']
    search_fields = ['payer__email', 'stripe_payment_intent_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
