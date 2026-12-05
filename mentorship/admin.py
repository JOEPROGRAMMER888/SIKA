from django.contrib import admin
from .models import Mentor, MentorshipMatch, SessionLog, Notification


class SessionLogInline(admin.TabularInline):
    model = SessionLog
    extra = 0


@admin.register(Mentor)
class MentorAdmin(admin.ModelAdmin):
    list_display = ("__str__", "expertise", "active")
    list_filter = ("active",)


@admin.register(MentorshipMatch)
class MentorshipMatchAdmin(admin.ModelAdmin):
    list_display = ("mentor", "youth", "status", "start_date")
    list_filter = ("status", "mentor")
    inlines = [SessionLogInline]


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "is_read", "created_at")
    list_filter = ("is_read",)
