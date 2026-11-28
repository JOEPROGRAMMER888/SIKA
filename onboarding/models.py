import secrets, string
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import models
from django.utils import timezone

class MembershipApplication(models.Model):
    ROLE_CHOICES = [
        ("youth", "Youth Member"),
        ("staff", "SIKA Staff / Officer"),
        ("mentor", "Mentor"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("approved", "Approved (Credentials Issued)"),
        ("rejected", "Declined"),
    ]

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    role_applied = models.CharField(max_length=20, choices=ROLE_CHOICES, default="youth")
    national_id_number = models.CharField(max_length=50, blank=True)
    bio_or_motivation = models.TextField(help_text="Tell us about your goals, skills, or department.")

    id_document = models.FileField(upload_to="applications/ids/", help_text="National ID, Passport, or Birth Certificate (PDF/JPG/PNG)")
    supporting_document = models.FileField(upload_to="applications/docs/", blank=True, null=True, help_text="CV, Business Plan, or Certificates (Optional)")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reviewer_notes = models.TextField(blank=True)

    issued_username = models.CharField(max_length=30, blank=True, editable=False)
    issued_temp_password = models.CharField(max_length=30, blank=True, editable=False)
    user_account = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, editable=False)

    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.full_name} ({self.get_role_applied_display()}) - {self.status}"

    def approve_and_issue_credentials(self):
        if self.user_account:
            return self.issued_username, self.issued_temp_password

        User = get_user_model()
        prefix = {"youth": "SKM", "staff": "SKS", "mentor": "SKT"}.get(self.role_applied, "SKM")
        yr = str(timezone.now().year)[-2:]
        alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

        while True:
            code = "".join(secrets.choice(alphabet) for _ in range(4))
            candidate = f"{prefix}{yr}{code}"
            if not User.objects.filter(username=candidate).exists():
                break

        temp_pw = "Sika#" + "".join(secrets.choice(string.digits) for _ in range(4))
        parts = self.full_name.strip().split(" ", 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ""

        user = User.objects.create_user(
            username=candidate,
            email=self.email,
            password=temp_pw,
            first_name=first_name,
            last_name=last_name,
            role=self.role_applied,
            is_staff=(self.role_applied == "staff"),
            is_active=True,
        )
        if hasattr(user, "must_change_password"):
            user.must_change_password = True
            user.save(update_fields=["must_change_password"])

        self.user_account = user
        self.issued_username = candidate
        self.issued_temp_password = temp_pw
        self.status = "approved"
        self.reviewed_at = timezone.now()
        self.save()

        try:
            send_mail(
                subject="Your SIKA Portal & App Login Credentials",
                message=(
                    f"Habari {first_name},\n\n"
                    f"Your SIKA {self.get_role_applied_display()} application has been approved!\n\n"
                    f"Permanent SIKA Username: {candidate}\n"
                    f"Temporary Password: {temp_pw}\n\n"
                    "Log in on the SIKA Mobile App or Web Portal and set your permanent password on first login.\n"
                    "Karibu SIKA!"
                ),
                from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@sikayouth.org"),
                recipient_list=[self.email],
                fail_silently=True,
            )
        except Exception:
            pass

        return candidate, temp_pw
