from django.contrib import admin, messages
from django.utils.html import format_html_join
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import MembershipApplication

@admin.register(MembershipApplication)
class MembershipApplicationAdmin(ModelAdmin):
    list_display = ("full_name", "role_applied", "phone", "display_status", "issued_username", "issued_temp_password", "submitted_at")
    list_filter = ("status", "role_applied", "submitted_at")
    search_fields = ("full_name", "email", "phone", "national_id_number", "issued_username")
    readonly_fields = ("issued_username", "issued_temp_password", "user_account", "submitted_at", "reviewed_at", "document_links")
    actions = ["approve_selected_applications", "decline_selected_applications"]

    fieldsets = (
        ("Applicant Details", {"fields": ("full_name", "email", "phone", "role_applied", "national_id_number", "bio_or_motivation")}),
        ("Uploaded Documents", {"fields": ("id_document", "supporting_document", "document_links")}),
        ("Staff Review (Change Status to Approved & Save to Issue Credentials)", {
            "fields": ("status", "reviewer_notes", "issued_username", "issued_temp_password", "submitted_at", "reviewed_at")
        }),
    )

    def document_links(self, obj):
        items = []
        if obj.id_document:
            items.append((obj.id_document.url, "Open ID Document"))
        if obj.supporting_document:
            items.append((obj.supporting_document.url, "Open Supporting Document"))
        if not items:
            return "No files uploaded"
        return format_html_join(" | ", '<a href="{}" target="_blank">{}</a>', items)
    document_links.short_description = "Quick Document Preview"

    @display(description="Status", label={"approved": "success", "pending": "warning", "rejected": "danger"})
    def display_status(self, obj):
        return obj.status

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.status == "approved" and not obj.user_account:
            uname, temp_pw = obj.approve_and_issue_credentials()
            self.message_user(
                request,
                f"Approved {obj.full_name}! Permanent SIKA Username: {uname} | Temporary Password: {temp_pw}",
                level=messages.SUCCESS,
            )

    @admin.action(description="Approve & Issue Permanent SIKA Username + Temp Password")
    def approve_selected_applications(self, request, queryset):
        issued = []
        for app in queryset.filter(user_account__isnull=True):
            uname, temp_pw = app.approve_and_issue_credentials()
            issued.append(f"{app.full_name} -> Username: {uname} | Temp Pass: {temp_pw}")
        if issued:
            self.message_user(request, "Approved & issued credentials: " + " ; ".join(issued), level=messages.SUCCESS)
        else:
            self.message_user(request, "Selected applications already have credentials issued.", level=messages.WARNING)

    @admin.action(description="Decline selected applications")
    def decline_selected_applications(self, request, queryset):
        queryset.update(status="rejected")
