from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Program, Enrollment

@admin.register(Program)
class ProgramAdmin(ModelAdmin):
    list_display = ("name", "program_type", "start_date", "end_date", "capacity", "display_status")
    list_filter = ("program_type", "status")
    search_fields = ("name", "description")
    fieldsets = (
        ("Program Overview", {"fields": ("name", "program_type", "status", "capacity")}),
        ("Schedule & Curriculum", {"fields": ("start_date", "end_date", "description")}),
    )

    @display(description="Status", label={"open": "success", "closed": "danger"})
    def display_status(self, obj):
        return obj.status

@admin.register(Enrollment)
class EnrollmentAdmin(ModelAdmin):
    list_display = ("youth", "program", "display_status", "applied_at")
    list_filter = ("status", "program")
    actions = ["approve_applications"]

    @display(description="Status", label={"applied": "warning", "approved": "success", "rejected": "danger", "completed": "info"})
    def display_status(self, obj):
        return obj.status

    @admin.action(description="Approve selected fellowship applications")
    def approve_applications(self, request, queryset):
        queryset.update(status="approved")
