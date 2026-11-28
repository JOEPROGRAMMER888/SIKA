from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import ChatRoom, ChatMessage, HubBooking

@admin.register(ChatRoom)
class ChatRoomAdmin(ModelAdmin):
    list_display = ("name", "slug", "is_active")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(ChatMessage)
class ChatMessageAdmin(ModelAdmin):
    list_display = ("sender", "room", "body", "flagged", "created_at")
    list_filter = ("room", "flagged")
    search_fields = ("body", "sender__username")

@admin.register(HubBooking)
class HubBookingAdmin(ModelAdmin):
    list_display = ("user", "resource", "date", "time_slot", "display_status")
    list_filter = ("status", "resource", "date")
    actions = ["approve_bookings"]

    @display(description="Status", label={"approved": "success", "pending": "warning", "declined": "danger"})
    def display_status(self, obj):
        return obj.status

    @admin.action(description="Approve selected Kibra Hub bookings")
    def approve_bookings(self, request, queryset):
        queryset.update(status="approved")
