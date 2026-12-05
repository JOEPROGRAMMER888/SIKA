from django.utils import timezone
from events.models import Event
from content.models import Post
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from programs.models import Program, Enrollment
from programs.serializers import ACTIVE
from youth.models import YouthProfile
from .forms import RegisterForm


def _open_programs():
    programs = list(Program.objects.filter(status=Program.Status.OPEN))
    for p in programs:
        taken = p.enrollments.filter(status__in=ACTIVE).count()
        p.spots_left = max(p.capacity - taken, 0)
    return programs


def home(request):
    upcoming_events = Event.objects.filter(start__gte=timezone.now()).order_by("start")[:2]
    if not upcoming_events:
        upcoming_events = Event.objects.order_by("-start")[:2]
    latest_posts = Post.objects.filter(published=True).order_by("-published_at")[:2]
    return render(request, "website/home.html", {
        "programs": _open_programs()[:3],
        "events": upcoming_events,
        "posts": latest_posts,
        "youth_count": YouthProfile.objects.count(),
    })


def programs(request):
    applied = set()
    if request.user.is_authenticated:
        applied = set(Enrollment.objects.filter(youth__user=request.user).values_list("program_id", flat=True))
    return render(request, "website/programs.html", {"programs": _open_programs(), "applied": applied})


@login_required
@require_POST
def apply(request, pk):
    program = get_object_or_404(Program, pk=pk, status=Program.Status.OPEN)
    try:
        profile = YouthProfile.objects.get(user=request.user)
    except YouthProfile.DoesNotExist:
        messages.error(request, "Only registered youth accounts can apply.")
        return redirect("programs")

    if Enrollment.objects.filter(youth=profile, program=program).exists():
        messages.error(request, "You have already applied to this program.")
    elif program.enrollments.filter(status__in=ACTIVE).count() >= program.capacity:
        messages.error(request, "Sorry, this program is full.")
    elif profile.is_minor and not profile.guardian_consent:
        messages.error(request, "Guardian consent is required to apply.")
    else:
        Enrollment.objects.create(youth=profile, program=program)
        messages.success(request, "Application sent! We will review it soon.")
        return redirect("my_applications")
    return redirect("programs")


def register(request):
    return redirect('apply_membership')

def _disabled_register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to SIKA! Your account is ready.")
        return redirect("programs")
    return render(request, "website/register.html", {"form": form})


@login_required
def my_applications(request):
    enrollments = Enrollment.objects.filter(youth__user=request.user).select_related("program")
    return render(request, "website/my_applications.html", {"enrollments": enrollments})


@login_required
def community_hub(request):
    from community.models import ChatRoom, ChatMessage, HubBooking
    rooms = list(ChatRoom.objects.filter(is_active=True))
    room_id = request.GET.get("room") or request.POST.get("room_id")
    active_room = next((r for r in rooms if str(r.id) == str(room_id)), rooms[0] if rooms else None)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "chat" and active_room:
            body = (request.POST.get("body") or "").strip()
            if body:
                ChatMessage.objects.create(room=active_room, sender=request.user, body=body)
            return redirect(f"/community/?room={active_room.id}")
        elif action == "book":
            HubBooking.objects.create(
                user=request.user,
                resource=request.POST.get("resource", "desk"),
                date=request.POST.get("date"),
                time_slot=request.POST.get("time_slot", "09:00 - 12:00"),
            )
            messages.success(request, "Hub space requested! Staff will confirm your slot shortly.")
            return redirect("community_hub")

    chat_messages = list(reversed(list(active_room.messages.filter(flagged=False).select_related("sender")[:50]))) if active_room else []
    bookings = HubBooking.objects.filter(user=request.user).order_by("-date")
    return render(request, "website/community.html", {
        "rooms": rooms,
        "active_room": active_room,
        "chat_messages": chat_messages,
        "bookings": bookings,
    })


def apply_membership(request):
    from onboarding.models import MembershipApplication
    checked_app = None
    if request.method == "POST":
        ftype = request.POST.get("form_type", "submit_app")
        if ftype == "check_status":
            em = request.POST.get("check_email", "").strip()
            ph = request.POST.get("check_phone", "").strip()
            checked_app = MembershipApplication.objects.filter(email__iexact=em, phone__icontains=ph[-7:] if len(ph) >= 7 else ph).first()
            if not checked_app:
                messages.error(request, "No matching application found for that email and phone number.")
        else:
            MembershipApplication.objects.create(
                full_name=request.POST.get("full_name", "").strip(),
                email=request.POST.get("email", "").strip(),
                phone=request.POST.get("phone", "").strip(),
                role_applied=request.POST.get("role_applied", "youth"),
                national_id_number=request.POST.get("national_id_number", "").strip(),
                bio_or_motivation=request.POST.get("bio_or_motivation", "").strip(),
                id_document=request.FILES.get("id_document"),
                supporting_document=request.FILES.get("supporting_document"),
            )
            messages.success(request, "Application submitted! Once staff reviews your documents, check your status on the right to get your permanent SIKA username and temporary password.")
            return redirect("apply_membership")
    return render(request, "website/apply.html", {"checked_app": checked_app})

@login_required
def force_password_change(request):
    from django.contrib.auth import update_session_auth_hash
    if request.method == "POST":
        p1 = request.POST.get("new_password", "")
        p2 = request.POST.get("confirm_password", "")
        if len(p1) < 8 or p1 != p2:
            messages.error(request, "Passwords must match and be at least 8 characters.")
        else:
            request.user.set_password(p1)
            if hasattr(request.user, "must_change_password"):
                request.user.must_change_password = False
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, f"Welcome to SIKA! Your permanent username is {request.user.username}.")
            return redirect("home")
    return render(request, "website/force_password_change.html")


@login_required
def post_login_router(request):
    if getattr(request.user, "must_change_password", False):
        return redirect("force_password_change")
    if request.user.is_staff:
        return redirect("/admin/")
    return redirect("home")

