import uuid
from django.db import models
from django.conf import settings


class HelperProfile(models.Model):

    class Category(models.TextChoices):
        HOUSEMAID  = 'housemaid',  'Housemaid'
        NANNY      = 'nanny',      'Nanny / Babysitter'
        DRIVER     = 'driver',     'Private Driver'
        CAREGIVER  = 'caregiver',  'Elderly Caregiver'
        CHEF       = 'chef',       'Personal Chef'

    class Nationality(models.TextChoices):
        FILIPINO    = 'Filipino',    'Filipino'
        INDIAN      = 'Indian',      'Indian'
        SRI_LANKAN  = 'Sri Lankan',  'Sri Lankan'
        INDONESIAN  = 'Indonesian',  'Indonesian'
        ETHIOPIAN   = 'Ethiopian',   'Ethiopian'
        KENYAN      = 'Kenyan',      'Kenyan'
        NEPALI      = 'Nepali',      'Nepali'
        BANGLADESHI = 'Bangladeshi', 'Bangladeshi'
        PAKISTANI   = 'Pakistani',   'Pakistani'
        OTHER       = 'Other',       'Other'

    class VerificationStatus(models.TextChoices):
        PENDING  = 'pending',  'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    id   = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='helper_profile',
        limit_choices_to={'role': 'helper'},
    )

    category    = models.CharField(max_length=20, choices=Category.choices, blank=True, default='')
    nationality = models.CharField(max_length=20, choices=Nationality.choices, blank=True, default='')
    bio         = models.TextField(blank=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    monthly_rate = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    languages   = models.JSONField(default=list)   # ['English', 'Arabic', …]
    skills      = models.JSONField(default=list)   # ['Cooking', 'Driving', …]

    # Availability
    availability_from = models.DateField(null=True, blank=True)
    is_available      = models.BooleanField(default=True)

    # Verification
    verification_status = models.CharField(
        max_length=10,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )
    is_featured = models.BooleanField(default=False)

    # Ratings (denormalised — updated via signals)
    rating       = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'helper_profiles'
        ordering = ['-is_featured', '-rating']

    def __str__(self):
        return f'{self.user.full_name} – {self.category}'


class HelperDocument(models.Model):

    class DocType(models.TextChoices):
        PASSPORT     = 'passport',     'Passport'
        MEDICAL_CERT = 'medical_cert', 'Medical Certificate'
        POLICE_CLEAR = 'police_clear', 'Police Clearance'
        WORK_PERMIT  = 'work_permit',  'Work Permit'
        OTHER        = 'other',        'Other'

    id      = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    helper  = models.ForeignKey(HelperProfile, on_delete=models.CASCADE, related_name='documents')
    doc_type = models.CharField(max_length=20, choices=DocType.choices)
    file    = models.FileField(upload_to='documents/')
    is_verified = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'helper_documents'

    def __str__(self):
        return f'{self.helper.user.full_name} – {self.doc_type}'
