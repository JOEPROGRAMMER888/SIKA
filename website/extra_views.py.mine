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
