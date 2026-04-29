from rest_framework import serializers
from apps.users.serializers import UserSerializer
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    reviewer_detail = UserSerializer(source='reviewer', read_only=True)

    class Meta:
        model  = Review
        fields = [
            'id', 'booking', 'reviewer', 'reviewer_detail', 'helper',
            'rating', 'text', 'response', 'is_flagged', 'created_at',
        ]
        read_only_fields = ['id', 'reviewer', 'response', 'is_flagged', 'created_at']

    def validate_booking(self, booking):
        user = self.context['request'].user
        if booking.family != user:
            raise serializers.ValidationError('You can only review your own bookings.')
        if booking.status != 'completed':
            raise serializers.ValidationError('Booking must be completed before reviewing.')
        if hasattr(booking, 'review'):
            raise serializers.ValidationError('You have already reviewed this booking.')
        return booking

    def create(self, validated_data):
        validated_data['reviewer'] = self.context['request'].user
        validated_data['helper']   = validated_data['booking'].helper
        return super().create(validated_data)


class ReviewResponseSerializer(serializers.Serializer):
    response = serializers.CharField()
