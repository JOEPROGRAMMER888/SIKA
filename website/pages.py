from django.shortcuts import render


def privacy(request):
    return render(request, "website/privacy.html")


def safeguarding(request):
    return render(request, "website/safeguarding.html")
