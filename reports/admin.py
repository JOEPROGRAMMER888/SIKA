from datetime import timedelta
from django.contrib import admin
from django.utils import timezone


def portal_data(user):
    now = timezone.now()
    cards, actions = [], []
    if user.has_perm("programs.view_enrollment"):
        from programs.models import Enrollment
        n = Enrollment.objects.filter(status="applied").count()
        cards.append({"label": "Applications to review", "value": n, "hot": n > 0,
                      "url": "/admin/programs/enrollment/?status__exact=applied"})
    if user.has_perm("donations.view_donation"):
        from donations.models import Donation
        n = Donation.objects.filter(status="pending").count()
        cards.append({"label": "Donations to confirm", "value": n, "hot": n > 0,
                      "url": "/admin/donations/donation/?status__exact=pending"})
    if user.has_perm("events.view_event"):
        from events.models import Event
        n = Event.objects.filter(start__gte=now, start__lte=now + timedelta(days=14)).count()
        cards.append({"label": "Events in next 14 days", "value": n, "hot": False,
                      "url": "/admin/events/event/"})
    if user.has_perm("youth.view_youthprofile"):
        from youth.models import YouthProfile
        n = YouthProfile.objects.filter(created_at__gte=now - timedelta(days=7)).count()
        cards.append({"label": "New youth this week", "value": n, "hot": False,
                      "url": "/admin/youth/youthprofile/"})
    for perm, label, url in [
        ("programs.add_program", "Add program", "/admin/programs/program/add/"),
        ("events.add_event", "Add event", "/admin/events/event/add/"),
        ("content.add_post", "Write news or story", "/admin/content/post/add/"),
        ("mentorship.add_mentorshipmatch", "Match a mentor", "/admin/mentorship/mentorshipmatch/add/"),
        ("donations.view_donation", "All donations", "/admin/donations/donation/"),
    ]:
        if user.has_perm(perm):
            actions.append({"label": label, "url": url})
    return cards, actions


if not getattr(admin.site, "_sika_portal", False):
    _original_index = admin.site.index

    def _index(request, extra_context=None):
        extra = dict(extra_context or {})
        extra["portal_cards"], extra["portal_actions"] = portal_data(request.user)
        return _original_index(request, extra)

    admin.site.index = _index
    admin.site._sika_portal = True
