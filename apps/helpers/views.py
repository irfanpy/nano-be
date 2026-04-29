from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from utils.permissions import IsHelper, IsAdmin
from .models import HelperProfile, HelperDocument
from .serializers import (
    HelperProfileSerializer, HelperListSerializer,
    HelperProfileUpdateSerializer, HelperDocumentSerializer,
)
from .filters import HelperFilter


class HelperListView(generics.ListAPIView):
    """GET /api/helpers/ — public search with filters"""
    serializer_class   = HelperListSerializer
    permission_classes = [AllowAny]
    filterset_class    = HelperFilter
    search_fields      = ['user__first_name', 'user__last_name', 'bio', 'skills']
    ordering_fields    = ['rating', 'monthly_rate', 'created_at']

    def get_queryset(self):
        return HelperProfile.objects.select_related('user').filter(
            verification_status='approved',
            user__is_active=True,
        )


class FeaturedHelperListView(generics.ListAPIView):
    """GET /api/helpers/featured/"""
    serializer_class   = HelperListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return HelperProfile.objects.select_related('user').filter(
            is_featured=True,
            verification_status='approved',
        )[:8]


class HelperDetailView(generics.RetrieveAPIView):
    """GET /api/helpers/<id>/"""
    serializer_class   = HelperProfileSerializer
    permission_classes = [AllowAny]
    queryset = HelperProfile.objects.select_related('user').prefetch_related('documents')
    lookup_field = 'id'


class MyHelperProfileView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/helpers/me/"""
    permission_classes = [IsAuthenticated, IsHelper]

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return HelperProfileUpdateSerializer
        return HelperProfileSerializer

    def get_object(self):
        profile, _ = HelperProfile.objects.get_or_create(user=self.request.user)
        return profile


class UploadAvatarView(APIView):
    """POST /api/helpers/me/avatar/"""
    permission_classes = [IsAuthenticated, IsHelper]
    parser_classes     = [MultiPartParser, FormParser]

    def post(self, request):
        user = request.user
        if 'avatar' not in request.FILES:
            return Response({'detail': 'No file provided.'}, status=status.HTTP_400_BAD_REQUEST)
        user.avatar = request.FILES['avatar']
        user.save()
        return Response({'avatar': request.build_absolute_uri(user.avatar.url)})


class UploadDocumentView(generics.CreateAPIView):
    """POST /api/helpers/me/documents/"""
    serializer_class   = HelperDocumentSerializer
    permission_classes = [IsAuthenticated, IsHelper]
    parser_classes     = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        serializer.save(helper=self.request.user.helper_profile)


class AdminHelperVerifyView(APIView):
    """PATCH /api/helpers/<id>/verify/  — admin only"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        status_val = request.data.get('verification_status')
        if status_val not in ('approved', 'rejected', 'pending'):
            return Response({'detail': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            helper = HelperProfile.objects.get(id=id)
            helper.verification_status = status_val
            helper.save()
            return Response(HelperProfileSerializer(helper).data)
        except HelperProfile.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
