from datetime import date
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from youth.models import YouthProfile

User = get_user_model()


class RegisterForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    username = forms.CharField(max_length=150)
    email = forms.EmailField(label="Email (used to reset your password)")
    password = forms.CharField(widget=forms.PasswordInput, help_text="At least 8 characters.")
    phone = forms.CharField(max_length=15, required=False)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    gender = forms.ChoiceField(choices=YouthProfile.Gender.choices)
    county = forms.CharField(max_length=50)
    education_level = forms.ChoiceField(choices=YouthProfile.Education.choices)
    skills = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
    interests = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
    guardian_name = forms.CharField(max_length=100, required=False, label="Guardian name (if under 18)")
    guardian_phone = forms.CharField(max_length=15, required=False, label="Guardian phone (if under 18)")
    guardian_consent = forms.BooleanField(required=False, label="My guardian consents (required if under 18)")
    data_consent = forms.BooleanField(required=False, label="I agree to SIKA storing my information to run its programs")

    def clean_username(self):
        value = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=value).exists():
            raise forms.ValidationError("This username is already taken.")
        return value

    def clean_email(self):
        value = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=value).exists():
            raise forms.ValidationError("This email is already registered.")
        return value

    def clean_password(self):
        value = self.cleaned_data["password"]
        validate_password(value)
        return value

    def clean(self):
        data = super().clean()
        dob = data.get("date_of_birth")
        if dob:
            today = date.today()
            if dob > today:
                self.add_error("date_of_birth", "Date cannot be in the future.")
            else:
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                if age < 18 and not (data.get("guardian_consent") and data.get("guardian_name")):
                    self.add_error("guardian_consent", "Under-18s need a guardian name and guardian consent.")
        if not data.get("data_consent"):
            self.add_error("data_consent", "You must agree to register.")
        return data

    @transaction.atomic
    def save(self):
        d = self.cleaned_data
        user = User.objects.create_user(
            username=d["username"], email=d["email"], password=d["password"],
            first_name=d["first_name"], last_name=d["last_name"],
            phone=d.get("phone", ""), role=User.Role.YOUTH,
        )
        YouthProfile.objects.create(
            user=user, date_of_birth=d["date_of_birth"], gender=d["gender"],
            county=d["county"], education_level=d["education_level"],
            skills=d.get("skills", ""), interests=d.get("interests", ""),
            guardian_name=d.get("guardian_name", ""), guardian_phone=d.get("guardian_phone", ""),
            guardian_consent=d.get("guardian_consent", False), data_consent=True,
        )
        return user

