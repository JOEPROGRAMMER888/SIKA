from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from website import pages, views as website_views

urlpatterns = [
    path("apply/", website_views.apply_membership, name="apply_membership"),
    path("set-password/", website_views.force_password_change, name="force_password_change"),
    path("post-login/", website_views.post_login_router, name="post_login_router"),
    path("api/community/", include("community.urls")),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/programs/", include("programs.urls")),
    path("api/", include("api.urls")),
    path("privacy/", pages.privacy, name="privacy"),
    path("safeguarding/", pages.safeguarding, name="safeguarding"),
    path("", include("website.auth_urls")),
    path("", include("reports.urls")),
    path("", include("donations.urls")),
    path("", include("website.extra_urls")),
    path("", include("website.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
