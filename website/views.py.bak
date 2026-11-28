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
    return render(request, "website/home.html", {
        "programs": _open_programs()[:3],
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
