from django.contrib import admin
from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "published", "published_at")
    list_editable = ("published",)
    list_filter = ("kind", "published")
    search_fields = ("title", "body")
    prepopulated_fields = {"slug": ("title",)}
