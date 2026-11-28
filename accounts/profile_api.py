from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from youth.models import YouthProfile

User = get_user_model()


class ProfileUpdateSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    email = serializers.EmailField(required=False)
    county = serializers.CharField(max_length=50, required=False)
    education_level = serializers.ChoiceField(choices=YouthProfile.Education.choices, required=False)
    skills = serializers.CharField(required=False, allow_blank=True)
    interests = serializers.CharField(required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exclude(pk=self.context["user"].pk).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value


def _payload(p):
    u = p.user
    return {
        "first_name": u.first_name, "last_name": u.last_name, "age": p.age,
        "phone": u.phone, "email": u.email, "gender": p.gender,
        "date_of_birth": p.date_of_birth, "county": p.county,
        "education_level": p.education_level, "skills": p.skills, "interests": p.interests,
    }


class MeView(APIView):
    def get(self, request):
        return Response(_payload(get_object_or_404(YouthProfile, user=request.user)))

    def patch(self, request):
        p = get_object_or_404(YouthProfile, user=request.user)
        ser = ProfileUpdateSerializer(data=request.data, context={"user": request.user})
        ser.is_valid(raise_exception=True)
        d = ser.validated_data
        with transaction.atomic():
            u = request.user
            if "phone" in d:
                u.phone = d["phone"]
            if "email" in d:
                u.email = d["email"]
            u.save()
            for k in ("county", "education_level", "skills", "interests"):
                if k in d:
                    setattr(p, k, d[k])
            p.save()
        return Response(_payload(p))


class DeleteAccountView(APIView):
    def post(self, request):
        if request.user.is_staff:
            return Response({"detail": "Staff accounts must be removed by an administrator."},
                            status=status.HTTP_403_FORBIDDEN)
        if not request.user.check_password(request.data.get("password", "")):
            return Response({"detail": "That password is not correct."}, status=status.HTTP_400_BAD_REQUEST)
        request.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
