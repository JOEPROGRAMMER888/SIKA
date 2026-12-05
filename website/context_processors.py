from mentorship.models import Notification


def notifications(request):
    if request.user.is_authenticated:
        qs = Notification.objects.filter(user=request.user, is_read=False)[:5]
        return {"unread_notifications": qs}
    return {"unread_notifications": []}
