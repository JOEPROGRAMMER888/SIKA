from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from mentorship.models import MentorshipMatch, SessionLog


@login_required
def my_mentees(request):
    matches = (
        MentorshipMatch.objects.filter(mentor__user=request.user, status="active")
        .select_related("youth__user")
        .order_by("-start_date")
    )

    if request.method == "POST":
        match_id = request.POST.get("match_id")
        topic = (request.POST.get("topic") or "").strip()
        notes = (request.POST.get("notes") or "").strip()
        session_date = request.POST.get("session_date")
        match = matches.filter(id=match_id).first()

        if match and topic:
            kwargs = {"match": match, "topic": topic, "notes": notes}
            if session_date:
                kwargs["date"] = session_date
            SessionLog.objects.create(**kwargs)
            messages.success(request, "Mentorship session logged.")
            return redirect("my_mentees")
        messages.error(request, "Please select a mentee and enter a session topic.")

    mentee_cards = [
        {
            "match": m,
            "mentee": m.youth.user,
            "sessions": SessionLog.objects.filter(match=m).order_by("-date"),
        }
        for m in matches
    ]
    return render(request, "website/my_mentees.html", {"mentee_cards": mentee_cards})


@login_required
def my_mentees(request):
    from mentorship.models import MentorshipMatch, SessionLog

    matches = (
        MentorshipMatch.objects.filter(mentor__user=request.user, status="active")
        .select_related("youth__user")
        .order_by("-start_date")
    )

    if request.method == "POST":
        match_id = request.POST.get("match_id")
        topic = (request.POST.get("topic") or "").strip()
        notes = (request.POST.get("notes") or "").strip()
        session_date = request.POST.get("session_date")
        match = matches.filter(id=match_id).first()

        if match and topic:
            kwargs = {"match": match, "topic": topic, "notes": notes}
            if session_date:
                kwargs["date"] = session_date
            SessionLog.objects.create(**kwargs)
            messages.success(request, "Mentorship session logged.")
            return redirect("my_mentees")
        messages.error(request, "Please select a mentee and enter a session topic.")

    mentee_cards = [
        {
            "match": m,
            "mentee": m.youth.user,
            "sessions": SessionLog.objects.filter(match=m).order_by("-date"),
        }
        for m in matches
    ]
    return render(request, "website/my_mentees.html", {"mentee_cards": mentee_cards})

# ---- added by repair script (only the missing views) ----
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from content.models import Post
from events.models import Event, EventRegistration
from mentorship.models import MentorshipMatch
from youth.models import YouthProfile

def _live_posts():
    return Post.objects.filter(published=True, published_at__lte=timezone.now())

def news_list(request):
    kind = request.GET.get("kind", "")
    posts = _live_posts()
    if kind in (Post.Kind.NEWS, Post.Kind.STORY):
        posts = posts.filter(kind=kind)
    return render(request, "website/news.html", {"posts": posts, "kind": kind})

def news_detail(request, slug):
    post = get_object_or_404(_live_posts(), slug=slug)
    return render(request, "website/post.html", {"post": post})

def events(request):
    upcoming = list(Event.objects.filter(start__gte=timezone.now()).order_by("start"))
    registered = set()
    if request.user.is_authenticated:
        registered = set(EventRegistration.objects.filter(
            youth__user=request.user).values_list("event_id", flat=True))
    for e in upcoming:
        e.spots_left = max(e.capacity - e.registrations.count(), 0)
    return render(request, "website/events.html", {"events": upcoming, "registered": registered})

@login_required
@require_POST
def event_register(request, pk):
    event = get_object_or_404(Event, pk=pk, registration_open=True, start__gte=timezone.now())
    try:
        profile = YouthProfile.objects.get(user=request.user)
    except YouthProfile.DoesNotExist:
        messages.error(request, "Only registered youth accounts can register for events.")
        return redirect("events")
    if EventRegistration.objects.filter(event=event, youth=profile).exists():
        messages.error(request, "You are already registered for this event.")
    elif event.registrations.count() >= event.capacity:
        messages.error(request, "Sorry, this event is full.")
    else:
        EventRegistration.objects.create(event=event, youth=profile)
        messages.success(request, "You are registered. See you there!")
    return redirect("events")

@login_required
def my_mentor(request):
    matches = (MentorshipMatch.objects.filter(youth__user=request.user)
               .select_related("mentor__user").prefetch_related("sessions"))
    return render(request, "website/my_mentor.html", {"matches": matches})

# ---- restored by repair script ----
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme


@login_required
@require_POST
def mark_notifications_read(request):
    from mentorship.models import Notification
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    nxt = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = "/"
    return redirect(nxt)
