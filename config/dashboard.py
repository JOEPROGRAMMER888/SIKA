from django.db.models import Sum
from donations.models import Donation
from events.models import EventRegistration
from programs.models import Enrollment
from youth.models import YouthProfile

def dashboard_callback(request, context):
    total_donated = Donation.objects.filter(status="completed").aggregate(total=Sum("amount"))["total"] or 0
    context.update({
        "kpi": [
            {"title": "Registered Youth", "metric": YouthProfile.objects.count(), "footer": "Active Kibra & Nairobi profiles"},
            {"title": "Fellowship Applications", "metric": Enrollment.objects.count(), "footer": f"{Enrollment.objects.filter(status='applied').count()} pending review"},
            {"title": "Summit & Event RSVPs", "metric": EventRegistration.objects.count(), "footer": "Beyond the Cliches & Hub events"},
            {"title": "Confirmed Donations", "metric": f"KES {total_donated:,}", "footer": f"{Donation.objects.filter(status='pending').count()} M-Pesa codes to verify"},
        ],
    })
    return context
