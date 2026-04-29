import uuid
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    id      = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    booking = models.OneToOneField('bookings.Booking', on_delete=models.CASCADE, related_name='review')
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_given')
    helper  = models.ForeignKey('helpers.HelperProfile', on_delete=models.CASCADE, related_name='reviews')

    rating  = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text    = models.TextField()
    response = models.TextField(blank=True)  # Helper's reply
    is_flagged = models.BooleanField(default=False)

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reviews'
        ordering = ['-created_at']

    def __str__(self):
        return f'Review by {self.reviewer} for {self.helper} – {self.rating}★'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self._update_helper_rating()

    def _update_helper_rating(self):
        from django.db.models import Avg, Count
        result = Review.objects.filter(helper=self.helper).aggregate(
            avg=Avg('rating'), count=Count('id')
        )
        self.helper.rating       = result['avg'] or 0
        self.helper.review_count = result['count']
        self.helper.save(update_fields=['rating', 'review_count'])
