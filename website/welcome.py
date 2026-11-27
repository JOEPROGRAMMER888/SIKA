from django.shortcuts import render
from . import views


def entry(request):
    if request.user.is_authenticated:
        return views.home(request)
    return render(request, "website/welcome.html")
