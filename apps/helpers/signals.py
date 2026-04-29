from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import HelperProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_helper_profile(sender, instance, created, **kwargs):
    if created and instance.role == 'helper':
        HelperProfile.objects.get_or_create(user=instance)
