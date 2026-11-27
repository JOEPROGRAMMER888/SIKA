from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("programs/", views.programs, name="programs"),
    path("programs/<int:pk>/apply/", views.apply, name="apply"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="website/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("my-applications/", views.my_applications, name="my_applications"),
]
