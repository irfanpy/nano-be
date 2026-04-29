from rest_framework import serializers
from apps.helpers.serializers import HelperListSerializer
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):
    helper_detail = HelperListSerializer(source='helper', read_only=True)
    family_name   = serializers.CharField(source='family.full_name', read_only=True)

    class Meta:
        model  = Booking
        fields = [
            'id', 'family', 'family_name', 'helper', 'helper_detail',
            'status', 'category', 'location', 'monthly_rate',
            'start_date', 'end_date',
            'visa_status', 'visa_notes',
            'contract_signed_family', 'contract_signed_helper',
            'contract_fully_signed', 'contract_signed_at',
            'family_notes', 'cancel_reason',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'family', 'status', 'visa_status',
            'contract_signed_family', 'contract_signed_helper',
            'contract_fully_signed', 'contract_signed_at',
            'created_at', 'updated_at',
        ]


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Booking
        fields = ['helper', 'category', 'location', 'monthly_rate',
                  'start_date', 'end_date', 'family_notes']

    def create(self, validated_data):
        validated_data['family'] = self.context['request'].user
        return super().create(validated_data)


class BookingStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Booking.Status.choices)
    cancel_reason = serializers.CharField(required=False, allow_blank=True)


class VisaStatusSerializer(serializers.Serializer):
    visa_status = serializers.ChoiceField(choices=Booking.VisaStatus.choices)
    visa_notes  = serializers.CharField(required=False, allow_blank=True)
