import requests
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView

from content.models import Post
from donations.forms import DonationForm
from donations.models import Donation
from donations.mpesa import stk_push
from events.models import Event, EventRegistration
from mentorship.models import MentorshipMatch
from youth.models import YouthProfile
from .serializers import PostSerializer, EventSerializer, MatchSerializer


def _live_posts():
    return Post.objects.filter(published=True, published_at__lte=timezone.now())


DONATION_PERMS = [AllowAny] if settings.PUBLIC_DONATIONS else [IsAuthenticated]


class PostListView(generics.ListAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        qs = _live_posts()
        kind = self.request.query_params.get("kind")
        return qs.filter(kind=kind) if kind in ("news", "story") else qs


class PostDetailView(generics.RetrieveAPIView):
    serializer_class = PostSerializer
    lookup_field = "slug"

    def get_queryset(self):
        return _live_posts()


class EventListView(generics.ListAPIView):
    serializer_class = EventSerializer

    def get_queryset(self):
        return Event.objects.filter(start__gte=timezone.now()).order_by("start")


class EventRegisterView(APIView):
    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk, registration_open=True, start__gte=timezone.now())
        profile = YouthProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({"detail": "Only registered youth accounts can register."},
                            status=status.HTTP_403_FORBIDDEN)
        if EventRegistration.objects.filter(event=event, youth=profile).exists():
            return Response({"detail": "You are already registered."}, status=status.HTTP_400_BAD_REQUEST)
        if event.registrations.count() >= event.capacity:
            return Response({"detail": "Sorry, this event is full."}, status=status.HTTP_400_BAD_REQUEST)
        EventRegistration.objects.create(event=event, youth=profile)
        return Response({"detail": "You are registered."}, status=status.HTTP_201_CREATED)


class MyMentorView(generics.ListAPIView):
    serializer_class = MatchSerializer

    def get_queryset(self):
        return (MentorshipMatch.objects.filter(youth__user=self.request.user)
                .select_related("mentor__user").prefetch_related("sessions"))


class DonateThrottle(SimpleRateThrottle):
    scope = "donate"
    rate = "10/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class DonateInfoView(APIView):
    permission_classes = DONATION_PERMS

    def get(self, request):
        manual = settings.MPESA_MODE == "manual"
        return Response({"mode": "manual" if manual else "stk",
                         "till": settings.MPESA_TILL if manual else ""})


class DonateView(APIView):
    permission_classes = DONATION_PERMS
    throttle_classes = [DonateThrottle]

    def post(self, request):
        manual = settings.MPESA_MODE == "manual"
        form = DonationForm(request.data)
        if not form.is_valid():
            errors = {k: [e["message"] for e in v] for k, v in form.errors.get_json_data().items()}
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)
        d = form.cleaned_data
        if manual and not d["mpesa_code"]:
            return Response(
                {"mpesa_code": ["Pay to the Till first, then enter the confirmation code from the SMS."]},
                status=status.HTTP_400_BAD_REQUEST)
        donation = Donation.objects.create(
            donor_name=d["donor_name"], email=d["email"], phone=d["phone"],
            amount=d["amount"], program=d["program"], method=Donation.Method.MPESA,
            mpesa_receipt=d["mpesa_code"],
        )
        if not manual and not (settings.MPESA_SIMULATE and settings.DEBUG):
            try:
                result = stk_push(donation.phone, donation.amount, f"SIKA{donation.pk}", "Donation")
                if result.get("ResponseCode") == "0":
                    donation.checkout_request_id = result["CheckoutRequestID"]
                else:
                    donation.status = Donation.Status.FAILED
                    donation.failure_reason = str(
                        result.get("errorMessage") or result.get("ResponseDescription") or "Request rejected")[:200]
            except (requests.RequestException, KeyError, ValueError):
                donation.status = Donation.Status.FAILED
                donation.failure_reason = "Could not reach M-Pesa"
            donation.save()
            if donation.status == Donation.Status.FAILED:
                return Response({"detail": "Could not start the M-Pesa payment.", "status": "failed"},
                                status=status.HTTP_502_BAD_GATEWAY)
        return Response({"ref": str(donation.ref), "status": donation.status},
                        status=status.HTTP_201_CREATED)

class DonationStatusView(APIView):
    permission_classes = DONATION_PERMS

    def get(self, request, ref):
        d = get_object_or_404(Donation, ref=ref)
        return Response({"ref": str(d.ref), "status": d.status, "amount": d.amount,
                         "mpesa_receipt": d.mpesa_receipt})




class ConfigView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"public_donations": settings.PUBLIC_DONATIONS})
