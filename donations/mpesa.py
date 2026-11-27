import base64
from datetime import datetime
import requests
from django.conf import settings


def _base():
    if settings.MPESA_ENV == "production":
        return "https://api.safaricom.co.ke"
    return "https://sandbox.safaricom.co.ke"


def normalize_phone(raw):
    p = "".join(ch for ch in raw if ch.isdigit())
    if len(p) == 10 and p[0] == "0":
        return "254" + p[1:]
    if len(p) == 12 and p.startswith("254"):
        return p
    if len(p) == 9 and p[0] in "17":
        return "254" + p
    return None


def _token():
    r = requests.get(
        _base() + "/oauth/v1/generate?grant_type=client_credentials",
        auth=(settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET),
        timeout=15,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def stk_push(phone, amount, reference, description):
    # For a Till: BusinessShortCode is the Store/HO number Safaricom gives you,
    # PartyB is the Till number, and the type is CustomerBuyGoodsOnline.
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password = base64.b64encode(
        f"{settings.MPESA_SHORTCODE}{settings.MPESA_PASSKEY}{timestamp}".encode()
    ).decode()
    callback = f"{settings.MPESA_CALLBACK_BASE}/donate/mpesa-callback/{settings.MPESA_CALLBACK_SECRET}/"
    payload = {
        "BusinessShortCode": settings.MPESA_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": settings.MPESA_TRANSACTION_TYPE,
        "Amount": int(amount),
        "PartyA": phone,
        "PartyB": settings.MPESA_TILL or settings.MPESA_SHORTCODE,
        "PhoneNumber": phone,
        "CallBackURL": callback,
        "AccountReference": reference[:12],
        "TransactionDesc": description[:13],
    }
    r = requests.post(
        _base() + "/mpesa/stkpush/v1/processrequest",
        json=payload,
        headers={"Authorization": f"Bearer {_token()}"},
        timeout=20,
    )
    return r.json()
