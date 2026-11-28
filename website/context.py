from django.conf import settings


def flags(request):
    return {"public_donations": settings.PUBLIC_DONATIONS}
