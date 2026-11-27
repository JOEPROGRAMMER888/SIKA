from django.db import models
from youth.models import YouthProfile


class Program(models.Model):
    class Type(models.TextChoices):
        SKILLS = "skills", "Skills training"
        MENTORSHIP = "mentorship", "Mentorship"
        ENTREPRENEURSHIP = "business", "Entrepreneurship"
        LIFESKILLS = "life", "Life skills"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        OPEN = "open", "Open for applications"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"

    name = models.CharField(max_length=150)
    program_type = models.CharField(max_length=20, choices=Type.choices)
    description = models.TextField()
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    capacity = models.PositiveIntegerField(default=30)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)

    def __str__(self):
        return self.name


class Enrollment(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        COMPLETED = "completed", "Completed"
        DROPPED = "dropped", "Dropped out"

    youth = models.ForeignKey(YouthProfile, on_delete=models.CASCADE, related_name="enrollments")
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="enrollments")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("youth", "program")

    def __str__(self):
        return f"{self.youth} -> {self.program}"
