from django.urls import path
from . import views

urlpatterns = [
    path("donate/", views.donate, name="donate"),
    path("donate/thanks/<uuid:ref>/", views.donation_status, name="donation_status"),
    path("donate/mpesa-callback/<str:secret>/", views.mpesa_callback),
]
