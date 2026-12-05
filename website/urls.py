from .extra_views import my_mentees
from .extra_views import mark_notifications_read
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('my-mentees/', my_mentees, name='my_mentees'),
    path('notifications/read/', mark_notifications_read, name='mark_notifications_read'),
    path("apply/", views.apply_membership, name="apply_membership"),
    path("set-password/", views.force_password_change, name="force_password_change"),
    path("post-login/", views.post_login_router, name="post_login_router"),
    path("community/", views.community_hub, name="community_hub"),
    path("", views.home, name="home"),
    path("programs/", views.programs, name="programs"),
    path("programs/<int:pk>/apply/", views.apply, name="apply"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="website/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("my-applications/", views.my_applications, name="my_applications"),
]



