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
