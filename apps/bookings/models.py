import uuid
from django.db import models
from django.conf import settings


class Booking(models.Model):

    class Status(models.TextChoices):
        PENDING   = 'pending',   'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        ACTIVE    = 'active',    'Active'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'
        DISPUTED  = 'disputed',  'Disputed'

    class VisaStatus(models.TextChoices):
        NOT_STARTED = 'not_started', 'Not Started'
        IN_PROGRESS = 'in_progress', 'In Progress'
        APPROVED    = 'approved',    'Approved'
        REJECTED    = 'rejected',    'Rejected'

    id     = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    family = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings_as_family',
        limit_choices_to={'role': 'family'},
    )
    helper = models.ForeignKey(
        'helpers.HelperProfile',
        on_delete=models.PROTECT,
        related_name='bookings',
    )

    status       = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    category     = models.CharField(max_length=20)
    location     = models.CharField(max_length=255)
    monthly_rate = models.DecimalField(max_digits=8, decimal_places=2)
    start_date   = models.DateField()
    end_date     = models.DateField(null=True, blank=True)

    # Visa
    visa_status      = models.CharField(max_length=15, choices=VisaStatus.choices, default=VisaStatus.NOT_STARTED)
    visa_notes       = models.TextField(blank=True)

    # Contract
    contract_signed_family = models.BooleanField(default=False)
    contract_signed_helper = models.BooleanField(default=False)
    contract_signed_at     = models.DateTimeField(null=True, blank=True)

    # Notes
    family_notes = models.TextField(blank=True)
    cancel_reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bookings'
        ordering = ['-created_at']

    def __str__(self):
        return f'Booking #{self.id} – {self.family} / {self.helper}'

    @property
    def contract_fully_signed(self):
        return self.contract_signed_family and self.contract_signed_helper
