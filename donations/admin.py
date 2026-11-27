import csv
from django.contrib import admin, messages
from django.db.models import Sum
from django.http import HttpResponse
from .models import Donation


def _safe(value):
    s = "" if value is None else str(value)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ("created_at", "donor_name", "amount", "method", "status", "program", "mpesa_receipt")
    list_filter = ("status", "method", "program")
    search_fields = ("donor_name", "phone", "email", "mpesa_receipt")
    date_hierarchy = "created_at"
    readonly_fields = ("ref", "checkout_request_id", "created_at")
    actions = ["mark_completed", "total_selected", "export_csv"]

    @admin.action(description="Mark selected as completed", permissions=["change"])
    def mark_completed(self, request, queryset):
        n = queryset.filter(status=Donation.Status.PENDING).update(status=Donation.Status.COMPLETED)
        self.message_user(request, f"{n} donation(s) marked completed.")

    @admin.action(description="Show total of selected (completed only)", permissions=["view"])
    def total_selected(self, request, queryset):
        total = queryset.filter(status=Donation.Status.COMPLETED).aggregate(t=Sum("amount"))["t"] or 0
        self.message_user(request, f"Completed total: KES {total:,}", messages.INFO)

    @admin.action(description="Export selected to CSV", permissions=["view"])
    def export_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="sika_donations.csv"'
        w = csv.writer(response)
        w.writerow(["Date", "Donor", "Phone", "Email", "Amount KES", "Method", "Status", "Program", "M-Pesa receipt"])
        for d in queryset:
            w.writerow([_safe(x) for x in [
                d.created_at.strftime("%Y-%m-%d %H:%M"), d.donor_name, d.phone, d.email,
                d.amount, d.get_method_display(), d.get_status_display(),
                d.program or "General", d.mpesa_receipt]])
        return response
