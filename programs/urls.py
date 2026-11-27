from django.urls import path
from .views import ProgramListView, ApplyView, MyEnrollmentsView

urlpatterns = [
    path("", ProgramListView.as_view()),
    path("my-enrollments/", MyEnrollmentsView.as_view()),
    path("<int:pk>/apply/", ApplyView.as_view()),
]
