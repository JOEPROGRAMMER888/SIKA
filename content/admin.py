from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from .models import Post

@admin.register(Post)
class PostAdmin(ModelAdmin):
    list_display = ("title", "display_kind", "published", "published_at")
    list_filter = ("kind", "published")
    search_fields = ("title", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        ("Header & Classification", {"fields": ("title", "slug", "kind", "image")}),
        ("Article Content", {"fields": ("summary", "body")}),
        ("Publishing", {"fields": ("published", "published_at")}),
    )

    @display(description="Type", label={"news": "info", "story": "success"})
    def display_kind(self, obj):
        return obj.kind
