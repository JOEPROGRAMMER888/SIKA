from django.db import models
from youth.models import YouthProfile


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    venue = models.CharField(max_length=200)
    start = models.DateTimeField()
    end = models.DateTimeField(null=True, blank=True)
    capacity = models.PositiveIntegerField(default=50)
    registration_open = models.BooleanField(default=True)

    class Meta:
        ordering = ["start"]

    def __str__(self):
        return self.title


class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE, related_name="event_registrations")
    registered_at = models.DateTimeField(auto_now_add=True)
    attended = models.BooleanField(default=False)

    class Meta:
        unique_together = ("event", "youth")

    def __str__(self):
        return f"{self.youth} - {self.event}"
