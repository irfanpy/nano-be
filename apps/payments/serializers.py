from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Payment
        fields = [
            'id', 'payer', 'booking', 'amount', 'currency',
            'status', 'payment_type', 'description',
            'created_at',
        ]
        read_only_fields = fields


class PaymentIntentSerializer(serializers.Serializer):
    booking_id  = serializers.UUIDField()
    amount      = serializers.DecimalField(max_digits=10, decimal_places=2)
    description = serializers.CharField(required=False, allow_blank=True)
