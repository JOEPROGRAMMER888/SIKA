import hmac
import json
import requests
from django.conf import settings
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .forms import DonationForm
from .models import Donation
from .mpesa import stk_push


def _manual():
    return settings.MPESA_MODE == "manual"


def donate(request):
    initial = {}
    if request.user.is_authenticated:
        initial = {
            "donor_name": request.user.get_full_name(),
            "email": request.user.email,
            "phone": getattr(request.user, "phone", ""),
        }
    form = DonationForm(request.POST or None, initial=initial)
    ctx = {"form": form, "manual": _manual(), "till": settings.MPESA_TILL}
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        if _manual() and not d["mpesa_code"]:
            form.add_error("mpesa_code", "Pay to the Till first, then enter the confirmation code from the SMS.")
            return render(request, "donations/donate.html", ctx)
        donation = Donation.objects.create(
            donor_name=d["donor_name"], email=d["email"], phone=d["phone"],
            amount=d["amount"], program=d["program"], method=Donation.Method.MPESA,
            mpesa_receipt=d["mpesa_code"],
        )
        if _manual():
            return redirect("donation_status", ref=donation.ref)
        if settings.MPESA_SIMULATE and settings.DEBUG:
            messages.success(request, "Test mode: donation recorded as pending. Mark it completed in the admin.")
            return redirect("donation_status", ref=donation.ref)
        try:
            result = stk_push(donation.phone, donation.amount, f"SIKA{donation.pk}", "Donation")
            if result.get("ResponseCode") == "0":
                donation.checkout_request_id = result["CheckoutRequestID"]
                donation.save()
                return redirect("donation_status", ref=donation.ref)
            donation.failure_reason = str(
                result.get("errorMessage") or result.get("ResponseDescription") or "Request rejected")[:200]
        except (requests.RequestException, KeyError, ValueError):
            donation.failure_reason = "Could not reach M-Pesa"
        donation.status = Donation.Status.FAILED
        donation.save()
        messages.error(request, "We could not start the M-Pesa payment. Please try again.")
    return render(request, "donations/donate.html", ctx)


def donation_status(request, ref):
    donation = get_object_or_404(Donation, ref=ref)
    return render(request, "donations/status.html", {"donation": donation, "manual": _manual()})


@csrf_exempt
@require_POST
def mpesa_callback(request, secret):
    if not hmac.compare_digest(secret, settings.MPESA_CALLBACK_SECRET):
        return HttpResponseForbidden()
    try:
        data = json.loads(request.body)["Body"]["stkCallback"]
    except (ValueError, KeyError, TypeError):
        return JsonResponse({"ResultCode": 0, "ResultDesc": "Ignored"})

    donation = Donation.objects.filter(checkout_request_id=data.get("CheckoutRequestID", "")).first()
    if donation and donation.status == Donation.Status.PENDING:
        if data.get("ResultCode") == 0:
            items = {i.get("Name"): i.get("Value")
                     for i in data.get("CallbackMetadata", {}).get("Item", [])}
            donation.status = Donation.Status.COMPLETED
            donation.mpesa_receipt = str(items.get("MpesaReceiptNumber", ""))[:50]
            if items.get("Amount"):
                donation.amount = int(float(items["Amount"]))
        else:
            donation.status = Donation.Status.FAILED
            donation.failure_reason = str(data.get("ResultDesc", ""))[:200]
        donation.save()
    return JsonResponse({"ResultCode": 0, "ResultDesc": "Accepted"})
