import csv
from collections import Counter
from datetime import date

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import render

from donations.models import Donation
from events.models import Event, EventRegistration
from mentorship.models import MentorshipMatch, SessionLog
from programs.models import Program
from youth.models import YouthProfile

AGE_ORDER = ["Under 18", "18-24", "25-29", "30-35", "36+"]


def _age(dob):
    t = date.today()
    return t.year - dob.year - ((t.month, t.day) < (dob.month, dob.day))


def _age_group(a):
    if a < 18:
        return "Under 18"
    if a < 25:
        return "18-24"
    if a < 30:
        return "25-29"
    if a < 36:
        return "30-35"
    return "36+"


def _bars(pairs):
    pairs = list(pairs)
    top = max([v for _, v in pairs], default=0) or 1
    return [{"label": l, "value": v, "pct": round(v * 100 / top)} for l, v in pairs]


def _safe(value):
    s = "" if value is None else str(value)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def build_stats(user):
    s = {}

    if user.has_perm("donations.view_donation"):
        done = Donation.objects.filter(status=Donation.Status.COMPLETED)
        agg = done.aggregate(total=Sum("amount"), n=Count("id"))
        months = done.annotate(m=TruncMonth("created_at")).values("m").annotate(t=Sum("amount")).order_by("m")
        progs = done.values("program__name").annotate(t=Sum("amount")).order_by("-t")
        s["donations"] = {
            "total": agg["total"] or 0,
            "count": agg["n"],
            "pending": Donation.objects.filter(status=Donation.Status.PENDING).count(),
            "months": _bars((m["m"].strftime("%b %Y"), m["t"]) for m in months),
            "programs": _bars((p["program__name"] or "General fund", p["t"]) for p in progs),
        }

    if user.has_perm("youth.view_youthprofile"):
        rows = list(YouthProfile.objects.values_list("date_of_birth", "gender", "county", "education_level"))
        genders = dict(YouthProfile.Gender.choices)
        edu = dict(YouthProfile.Education.choices)
        ages = Counter(_age_group(_age(r[0])) for r in rows)
        s["youth"] = {
            "total": len(rows),
            "minors": ages.get("Under 18", 0),
            "gender": _bars(Counter(genders.get(r[1], r[1]) for r in rows).most_common()),
            "age": _bars((g, ages.get(g, 0)) for g in AGE_ORDER),
            "county": _bars(Counter(r[2].strip().title() for r in rows).most_common(10)),
            "education": _bars(Counter(edu.get(r[3], r[3]) for r in rows).most_common()),
        }

    if user.has_perm("programs.view_program"):
        qs = Program.objects.annotate(
            applied=Count("enrollments"),
            approved=Count("enrollments", filter=Q(enrollments__status="approved")),
            completed=Count("enrollments", filter=Q(enrollments__status="completed")),
            dropped=Count("enrollments", filter=Q(enrollments__status="dropped")),
        ).order_by("-id")
        table = []
        for p in qs:
            enrolled = p.approved + p.completed + p.dropped
            table.append({
                "name": p.name, "status": p.get_status_display(), "capacity": p.capacity,
                "applied": p.applied, "enrolled": enrolled, "completed": p.completed,
                "rate": round(p.completed * 100 / enrolled) if enrolled else None,
            })
        s["programs"] = table

    if user.has_perm("events.view_event"):
        s["events"] = {
            "events": Event.objects.count(),
            "registrations": EventRegistration.objects.count(),
            "attended": EventRegistration.objects.filter(attended=True).count(),
        }

    if user.has_perm("mentorship.view_mentorshipmatch"):
        mins = SessionLog.objects.aggregate(m=Sum("duration_minutes"))["m"] or 0
        s["mentorship"] = {
            "matches": MentorshipMatch.objects.count(),
            "active": MentorshipMatch.objects.filter(status="active").count(),
            "sessions": SessionLog.objects.count(),
            "hours": round(mins / 60, 1),
        }
    return s


@staff_member_required
def dashboard(request):
    return render(request, "reports/dashboard.html", {"s": build_stats(request.user)})


@staff_member_required
def export(request):
    s = build_stats(request.user)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="sika_impact_report.csv"'
    w = csv.writer(response)
    w.writerow(["Section", "Item", "Value"])

    def put(section, item, value):
        w.writerow([_safe(section), _safe(item), _safe(value)])

    d = s.get("donations")
    if d:
        put("Donations", "Total raised (KES)", d["total"])
        put("Donations", "Completed donations", d["count"])
        for b in d["months"]:
            put("Donations by month (KES)", b["label"], b["value"])
        for b in d["programs"]:
            put("Donations by program (KES)", b["label"], b["value"])
    y = s.get("youth")
    if y:
        put("Youth", "Registered", y["total"])
        put("Youth", "Under 18", y["minors"])
        for key, title in [("gender", "Gender"), ("age", "Age group"), ("county", "County"), ("education", "Education")]:
            for b in y[key]:
                put("Youth by " + title, b["label"], b["value"])
    for p in s.get("programs", []):
        put("Program: " + p["name"], "Applied", p["applied"])
        put("Program: " + p["name"], "Enrolled", p["enrolled"])
        put("Program: " + p["name"], "Completed", p["completed"])
        put("Program: " + p["name"], "Completion rate %", "" if p["rate"] is None else p["rate"])
    e = s.get("events")
    if e:
        for k, v in e.items():
            put("Events", k.title(), v)
    m = s.get("mentorship")
    if m:
        for k, v in m.items():
            put("Mentorship", k.title(), v)
    return response
