from django.contrib import admin
from .models import Mentor, MentorshipMatch, SessionLog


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
