from django.contrib import admin
from .models import Event, EventRegistration


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "venue", "start", "capacity", "registration_open", "registered")
    list_filter = ("registration_open",)

    @admin.display(description="Registered")
    def registered(self, obj):
        return obj.registrations.count()


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ("event", "youth", "registered_at", "attended")
    list_editable = ("attended",)
    list_filter = ("event", "attended")
