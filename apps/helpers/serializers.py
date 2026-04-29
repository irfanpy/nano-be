from rest_framework import serializers
from apps.users.serializers import UserSerializer
from .models import HelperProfile, HelperDocument


class HelperDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model  = HelperDocument
        fields = ['id', 'doc_type', 'file', 'is_verified', 'uploaded_at']
        read_only_fields = ['id', 'is_verified', 'uploaded_at']


class HelperProfileSerializer(serializers.ModelSerializer):
    user      = UserSerializer(read_only=True)
    documents = HelperDocumentSerializer(many=True, read_only=True)

    class Meta:
        model  = HelperProfile
        fields = [
            'id', 'user', 'category', 'nationality', 'bio',
            'experience_years', 'monthly_rate', 'languages', 'skills',
            'availability_from', 'is_available',
            'verification_status', 'is_featured',
            'rating', 'review_count', 'documents',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'user', 'verification_status', 'is_featured',
                            'rating', 'review_count', 'created_at', 'updated_at']


class HelperListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for search results list."""
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    avatar    = serializers.ImageField(source='user.avatar',   read_only=True)

    class Meta:
        model  = HelperProfile
        fields = [
            'id', 'full_name', 'avatar', 'category', 'nationality',
            'experience_years', 'monthly_rate', 'is_available',
            'verification_status', 'rating', 'review_count',
        ]


class HelperProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = HelperProfile
        fields = [
            'category', 'nationality', 'bio',
            'experience_years', 'monthly_rate', 'languages', 'skills',
            'availability_from', 'is_available',
        ]
