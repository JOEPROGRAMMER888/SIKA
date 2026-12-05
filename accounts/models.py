from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        STAFF = "staff", "Staff"
        MENTOR = "mentor", "Mentor"
        YOUTH = "youth", "Youth"
        DONOR = "donor", "Donor"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.YOUTH)
    must_change_password = models.BooleanField(default=False)
    phone = models.CharField(max_length=15, blank=True)
    expo_push_token = models.CharField(max_length=255, blank=True)


