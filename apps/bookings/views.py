from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from utils.permissions import IsFamily, IsHelper, IsAdmin
from .models import Booking
from .serializers import (
    BookingSerializer, BookingCreateSerializer,
    BookingStatusSerializer, VisaStatusSerializer,
)


class BookingListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/bookings/  — list caller's bookings
    POST /api/bookings/  — create booking (family only)
    """
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BookingCreateSerializer
        return BookingSerializer

    def get_queryset(self):
        user = self.request.user
        qs   = Booking.objects.select_related('family', 'helper__user')
        if user.role == 'family':
            return qs.filter(family=user)
        if user.role == 'helper':
            return qs.filter(helper=user.helper_profile)
        return qs  # admin sees all

    def create(self, request, *args, **kwargs):
        if request.user.role != 'family':
            return Response({'detail': 'Only families can create bookings.'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)


class BookingDetailView(generics.RetrieveAPIView):
    """GET /api/bookings/<id>/"""
    serializer_class   = BookingSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        qs   = Booking.objects.select_related('family', 'helper__user')
        if user.role == 'family':
            return qs.filter(family=user)
        if user.role == 'helper':
            return qs.filter(helper=user.helper_profile)
        return qs


class BookingStatusUpdateView(APIView):
    """PATCH /api/bookings/<id>/status/"""
    permission_classes = [IsAuthenticated]

    def patch(self, request, id):
        serializer = BookingStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status    = serializer.validated_data['status']
        cancel_reason = serializer.validated_data.get('cancel_reason', '')

        try:
            booking = Booking.objects.get(id=id)
        except Booking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        # Permission: family can cancel; helper can confirm/reject; admin can do anything
        if user.role == 'family' and new_status not in ('cancelled',):
            return Response({'detail': 'Families can only cancel bookings.'}, status=status.HTTP_403_FORBIDDEN)
        if user.role == 'helper' and new_status not in ('confirmed', 'cancelled', 'completed'):
            return Response({'detail': 'Invalid status transition.'}, status=status.HTTP_403_FORBIDDEN)

        booking.status = new_status
        if cancel_reason:
            booking.cancel_reason = cancel_reason
        booking.save()
        return Response(BookingSerializer(booking).data)


class ContractSignView(APIView):
    """POST /api/bookings/<id>/contract/sign/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            booking = Booking.objects.get(id=id)
        except Booking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if user.role == 'family' and booking.family == user:
            booking.contract_signed_family = True
        elif user.role == 'helper' and booking.helper == user.helper_profile:
            booking.contract_signed_helper = True
        else:
            return Response({'detail': 'Not authorised.'}, status=status.HTTP_403_FORBIDDEN)

        if booking.contract_signed_family and booking.contract_signed_helper:
            booking.contract_signed_at = timezone.now()
            booking.status = Booking.Status.ACTIVE

        booking.save()
        return Response(BookingSerializer(booking).data)


class VisaStatusUpdateView(APIView):
    """PATCH /api/bookings/<id>/visa/  — admin only"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def patch(self, request, id):
        serializer = VisaStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            booking = Booking.objects.get(id=id)
            booking.visa_status = serializer.validated_data['visa_status']
            booking.visa_notes  = serializer.validated_data.get('visa_notes', booking.visa_notes)
            booking.save()
            return Response(BookingSerializer(booking).data)
        except Booking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
