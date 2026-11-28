from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Donation

@admin.register(Donation)
class DonationAdmin(ModelAdmin):
    list_display = ("ref", "donor_name", "phone", "amount", "method", "mpesa_receipt", "display_status", "created_at")
    list_filter = ("status", "method", "program")
    search_fields = ("donor_name", "phone", "mpesa_receipt", "ref")
    actions = ["confirm_mpesa_donations"]

    @display(description="Status", label={"completed": "success", "pending": "warning", "failed": "danger"})
    def display_status(self, obj):
        return obj.status

    @admin.action(description="Confirm selected M-Pesa donations as Completed")
    def confirm_mpesa_donations(self, request, queryset):
        queryset.update(status="completed")
