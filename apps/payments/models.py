import uuid
from django.db import models
from django.conf import settings


class Payment(models.Model):

    class Status(models.TextChoices):
        PENDING   = 'pending',   'Pending'
        SUCCEEDED = 'succeeded', 'Succeeded'
        FAILED    = 'failed',    'Failed'
        REFUNDED  = 'refunded',  'Refunded'

    class PaymentType(models.TextChoices):
        BOOKING      = 'booking',      'Booking Payment'
        SUBSCRIPTION = 'subscription', 'Subscription'
        REFUND       = 'refund',       'Refund'

    id              = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payer           = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='payments')
    booking         = models.ForeignKey('bookings.Booking', on_delete=models.PROTECT, related_name='payments', null=True, blank=True)
    amount          = models.DecimalField(max_digits=10, decimal_places=2)
    currency        = models.CharField(max_length=3, default='AED')
    status          = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    payment_type    = models.CharField(max_length=20, choices=PaymentType.choices, default=PaymentType.BOOKING)

    # Stripe
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)
    stripe_charge_id         = models.CharField(max_length=255, blank=True)

    description = models.CharField(max_length=255, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def __str__(self):
        return f'Payment {self.id} – {self.amount} {self.currency} ({self.status})'
