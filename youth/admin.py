from django.contrib import admin
from .models import YouthProfile
from unfold.admin import ModelAdmin as UnfoldModelAdmin, TabularInline as UnfoldTabularInline, StackedInline as UnfoldStackedInline


@admin.register(YouthProfile)
class YouthProfileAdmin(UnfoldModelAdmin):
    list_display = ("__str__", "gender", "county", "education_level", "guardian_consent")
    list_filter = ("gender", "county", "education_level", "guardian_consent")
    search_fields = ("user__first_name", "user__last_name", "user__username")
