from django.urls import path
from . import extra_views as views

urlpatterns = [
    path("news/", views.news_list, name="news"),
    path("news/<slug:slug>/", views.news_detail, name="news_detail"),
    path("events/", views.events, name="events"),
    path("events/<int:pk>/register/", views.event_register, name="event_register"),
    path("my-mentor/", views.my_mentor, name="my_mentor"),
]
