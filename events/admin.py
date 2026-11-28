from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Event, EventRegistration

@admin.register(Event)
class EventAdmin(ModelAdmin):
    list_display = ("title", "venue", "start", "end", "capacity", "registration_open")
    list_filter = ("registration_open", "venue")
    search_fields = ("title", "description", "venue")
    fieldsets = (
        ("Event Details", {"fields": ("title", "venue", "capacity", "registration_open")}),
        ("Schedule & Agenda", {"fields": ("start", "end", "description")}),
    )

@admin.register(EventRegistration)
class EventRegistrationAdmin(ModelAdmin):
    list_display = ("youth", "event", "attended", "registered_at")
    list_filter = ("event", "attended")
    actions = ["mark_attended"]

    @admin.action(description="Mark selected youth as attended")
    def mark_attended(self, request, queryset):
        queryset.update(attended=True)
