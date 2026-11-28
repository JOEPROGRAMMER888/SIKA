from django.urls import path
from . import views

urlpatterns = [
    path("rooms/", views.room_list),
    path("rooms/<int:room_id>/messages/", views.room_messages),
    path("bookings/", views.my_bookings),
]
