from django.conf import settings
from django.db import models
from youth.models import YouthProfile


class Mentor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={"role": "mentor"}
    )
    bio = models.TextField(blank=True)
    expertise = models.CharField(max_length=200, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class MentorshipMatch(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        COMPLETED = "completed", "Completed"

    mentor = models.ForeignKey(Mentor, on_delete=models.CASCADE, related_name="matches")
    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE, related_name="mentorships")
    start_date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    goals = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "mentorship matches"

    def __str__(self):
        return f"{self.mentor} / {self.youth}"


class SessionLog(models.Model):
    match = models.ForeignKey(MentorshipMatch, on_delete=models.CASCADE, related_name="sessions")
    date = models.DateField()
    duration_minutes = models.PositiveIntegerField(default=60)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.match} on {self.date}"


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user}: {self.title}"
