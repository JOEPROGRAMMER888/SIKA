from django.contrib import admin
from .models import Mentor, MentorshipMatch, SessionLog, Notification
from unfold.admin import ModelAdmin as UnfoldModelAdmin, TabularInline as UnfoldTabularInline, StackedInline as UnfoldStackedInline


class SessionLogInline(UnfoldTabularInline):
    model = SessionLog
    extra = 0


@admin.register(Mentor)
class MentorAdmin(UnfoldModelAdmin):
    list_display = ("__str__", "expertise", "active")
    list_filter = ("active",)


@admin.register(MentorshipMatch)
class MentorshipMatchAdmin(UnfoldModelAdmin):
    list_display = ("mentor", "youth", "status", "start_date")
    list_filter = ("status", "mentor")
    inlines = [SessionLogInline]


@admin.register(Notification)
class NotificationAdmin(UnfoldModelAdmin):
    list_display = ("user", "title", "is_read", "created_at")
    list_filter = ("is_read",)
