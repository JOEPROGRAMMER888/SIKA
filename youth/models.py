from datetime import date
from django.conf import settings
from django.db import models


class YouthProfile(models.Model):
    class Gender(models.TextChoices):
        FEMALE = "F", "Female"
        MALE = "M", "Male"
        OTHER = "O", "Other / prefer not to say"

    class Education(models.TextChoices):
        PRIMARY = "primary", "Primary"
        SECONDARY = "secondary", "Secondary"
        COLLEGE = "college", "College / TVET"
        UNIVERSITY = "university", "University"
        NONE = "none", "None"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=Gender.choices)
    county = models.CharField(max_length=50)
    education_level = models.CharField(max_length=15, choices=Education.choices)
    skills = models.TextField(blank=True)
    interests = models.TextField(blank=True)

    # Safeguarding
    guardian_name = models.CharField(max_length=100, blank=True)
    guardian_phone = models.CharField(max_length=15, blank=True)
    guardian_consent = models.BooleanField(default=False)
    data_consent = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def age(self):
        today = date.today()
        dob = self.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    @property
    def is_minor(self):
        return self.age < 18

    def __str__(self):
        return self.user.get_full_name() or self.user.username
