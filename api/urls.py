from django.urls import path
from . import views

urlpatterns = [
    path("config/", views.ConfigView.as_view()),
    path("news/", views.PostListView.as_view()),
    path("news/<slug:slug>/", views.PostDetailView.as_view()),
    path("events/", views.EventListView.as_view()),
    path("events/<int:pk>/register/", views.EventRegisterView.as_view()),
    path("my-mentor/", views.MyMentorView.as_view()),
    path("donate/", views.DonateView.as_view()),
    path("donate/info/", views.DonateInfoView.as_view()),
    path("donate/<uuid:ref>/", views.DonationStatusView.as_view()),
]


