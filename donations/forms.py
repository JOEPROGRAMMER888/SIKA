from django import forms
from programs.models import Program
from .mpesa import normalize_phone
from .models import Donation


class DonationForm(forms.Form):
    donor_name = forms.CharField(max_length=100, required=False, label="Your name (optional)")
    email = forms.EmailField(required=False, label="Email (optional, for a receipt)")
    phone = forms.CharField(max_length=15, label="Your M-Pesa phone number",
                            help_text="For example 0712345678")
    amount = forms.IntegerField(min_value=10, max_value=150000, label="Amount (KES)")
    mpesa_code = forms.CharField(max_length=20, required=False, label="M-Pesa confirmation code",
                                 help_text="From the SMS after you pay, e.g. SHK4X7ABC1")
    program = forms.ModelChoiceField(
        queryset=Program.objects.filter(status=Program.Status.OPEN),
        required=False, empty_label="Where it is needed most", label="Support a program",
    )

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data["phone"])
        if not phone:
            raise forms.ValidationError("Enter a valid Safaricom number like 0712345678.")
        return phone

    def clean_mpesa_code(self):
        code = self.cleaned_data.get("mpesa_code", "").strip().upper()
        if code:
            if not code.isalnum() or len(code) < 8:
                raise forms.ValidationError("That code does not look right. Copy it from the M-Pesa SMS.")
            if Donation.objects.filter(mpesa_receipt=code).exists():
                raise forms.ValidationError("This code has already been recorded.")
        return code
