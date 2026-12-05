from datetime import date
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from youth.models import YouthProfile
from .models import Mentor


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_role_profile(sender, instance, **kwargs):
    role = getattr(instance, "role", "youth")
    if role == "youth":
        YouthProfile.objects.get_or_create(
            user=instance,
            defaults={
                "date_of_birth": date(2004, 1, 1),
                "gender": "O",
                "county": "Nairobi",
                "education_level": "secondary",
            },
        )
    elif role == "mentor":
        Mentor.objects.get_or_create(user=instance)
