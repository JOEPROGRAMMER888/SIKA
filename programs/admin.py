from django.contrib import admin
from .models import Program, Enrollment


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "program_type", "status", "start_date", "capacity")
    list_editable = ("status",)
    list_filter = ("program_type", "status")
    actions = ["mark_open", "mark_draft"]

    @admin.action(description="Open selected programs for applications")
    def mark_open(self, request, queryset):
        queryset.update(status=Program.Status.OPEN)

    @admin.action(description="Set selected programs back to Draft")
    def mark_draft(self, request, queryset):
        queryset.update(status=Program.Status.DRAFT)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("youth", "program", "status", "applied_at")
    list_filter = ("status", "program")
