from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from youth.models import YouthProfile

User = get_user_model()


class ProfileForm(forms.Form):
    phone = forms.CharField(max_length=15, required=False)
    email = forms.EmailField(label="Email (used to reset your password)")
    county = forms.CharField(max_length=50)
    education_level = forms.ChoiceField(choices=YouthProfile.Education.choices)
    skills = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
    interests = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_email(self):
        v = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=v).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError("This email is already registered.")
        return v


@login_required
def profile(request):
    prof = YouthProfile.objects.filter(user=request.user).first()
    if not prof:
        messages.error(request, "Only youth accounts have a profile page.")
        return redirect("home")
    u = request.user
    initial = {"phone": u.phone, "email": u.email, "county": prof.county,
               "education_level": prof.education_level, "skills": prof.skills, "interests": prof.interests}
    form = ProfileForm(request.POST or None, initial=initial, user=u)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        u.phone = d["phone"]
        u.email = d["email"]
        u.save(update_fields=["phone", "email"])
        prof.county = d["county"]
        prof.education_level = d["education_level"]
        prof.skills = d["skills"]
        prof.interests = d["interests"]
        prof.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "website/profile.html", {"form": form})


@login_required
def delete_account(request):
    if request.user.is_staff:
        messages.error(request, "Staff accounts must be removed by an administrator.")
        return redirect("home")
    error = ""
    if request.method == "POST":
        if request.user.check_password(request.POST.get("password", "")):
            user = request.user
            logout(request)
            user.delete()
            messages.success(request, "Your account and data have been deleted.")
            return redirect("home")
        error = "That password is not correct."
    return render(request, "website/delete_account.html", {"error": error})
