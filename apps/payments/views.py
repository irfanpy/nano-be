import stripe
from django.conf import settings
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.bookings.models import Booking
from utils.permissions import IsAdmin
from .models import Payment
from .serializers import PaymentSerializer, PaymentIntentSerializer

stripe.api_key = settings.STRIPE_SECRET_KEY


class PaymentHistoryView(generics.ListAPIView):
    """GET /api/payments/history/"""
    serializer_class   = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Payment.objects.all()
        return Payment.objects.filter(payer=user)


class CreatePaymentIntentView(APIView):
    """POST /api/payments/intent/"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PaymentIntentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            booking = Booking.objects.get(id=data['booking_id'], family=request.user)
        except Booking.DoesNotExist:
            return Response({'detail': 'Booking not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Amount in fils (AED smallest unit = fils, 1 AED = 100 fils)
        amount_fils = int(data['amount'] * 100)

        intent = stripe.PaymentIntent.create(
            amount=amount_fils,
            currency='aed',
            metadata={
                'booking_id': str(booking.id),
                'user_id':    str(request.user.id),
            },
        )

        # Create a pending payment record
        Payment.objects.create(
            payer=request.user,
            booking=booking,
            amount=data['amount'],
            currency='AED',
            status=Payment.Status.PENDING,
            stripe_payment_intent_id=intent.id,
            description=data.get('description', f'Booking {booking.id}'),
        )

        return Response({'client_secret': intent.client_secret})


class ConfirmPaymentView(APIView):
    """POST /api/payments/<id>/confirm/"""
    permission_classes = [IsAuthenticated]

    def post(self, request, id):
        try:
            payment = Payment.objects.get(id=id, payer=request.user)
        except Payment.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        payment.status = Payment.Status.SUCCEEDED
        payment.save()
        return Response(PaymentSerializer(payment).data)


class RefundView(APIView):
    """POST /api/payments/<id>/refund/  — admin only"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, id):
        try:
            payment = Payment.objects.get(id=id)
        except Payment.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if payment.stripe_charge_id:
            stripe.Refund.create(charge=payment.stripe_charge_id)

        payment.status = Payment.Status.REFUNDED
        payment.save()
        return Response(PaymentSerializer(payment).data)


class StripeWebhookView(APIView):
    """POST /api/payments/webhook/  — Stripe webhook handler"""
    permission_classes = []  # Stripe hits this directly

    def post(self, request):
        payload    = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError):
            return Response(status=status.HTTP_400_BAD_REQUEST)

        if event['type'] == 'payment_intent.succeeded':
            intent = event['data']['object']
            Payment.objects.filter(
                stripe_payment_intent_id=intent['id']
            ).update(status=Payment.Status.SUCCEEDED)

        elif event['type'] == 'payment_intent.payment_failed':
            intent = event['data']['object']
            Payment.objects.filter(
                stripe_payment_intent_id=intent['id']
            ).update(status=Payment.Status.FAILED)

        return Response({'received': True})
