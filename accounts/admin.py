from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
from unfold.admin import ModelAdmin as UnfoldModelAdmin, TabularInline as UnfoldTabularInline, StackedInline as UnfoldStackedInline
from unfold.forms import AdminPasswordChangeForm as UnfoldAdminPasswordChangeForm, UserChangeForm as UnfoldUserChangeForm, UserCreationForm as UnfoldUserCreationForm


@admin.register(User)
class CustomUserAdmin(UserAdmin, UnfoldModelAdmin):
    form = UnfoldUserChangeForm
    add_form = UnfoldUserCreationForm
    change_password_form = UnfoldAdminPasswordChangeForm 
    fieldsets = UserAdmin.fieldsets + (("SIKA", {"fields": ("role", "phone")}),)
    list_display = ("username", "email", "role", "is_active")
    list_filter = ("role", "is_active")


admin.site.site_header = "SIKA"
admin.site.site_title = "SIKA Staff"
admin.site.index_title = "Staff portal"


from django.contrib.auth.models import Group
from django.contrib.auth.admin import GroupAdmin as _BaseGroupAdmin

try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass


@admin.register(Group)
class SikaGroupAdmin(_BaseGroupAdmin, UnfoldModelAdmin):
    pass
