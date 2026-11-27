from datetime import date
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from youth.models import YouthProfile

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    date_of_birth = serializers.DateField()
    gender = serializers.ChoiceField(choices=YouthProfile.Gender.choices)
    county = serializers.CharField(max_length=50)
    education_level = serializers.ChoiceField(choices=YouthProfile.Education.choices)
    skills = serializers.CharField(required=False, allow_blank=True)
    interests = serializers.CharField(required=False, allow_blank=True)
    guardian_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    guardian_phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    guardian_consent = serializers.BooleanField(default=False)
    data_consent = serializers.BooleanField(default=False)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        dob = attrs["date_of_birth"]
        today = date.today()
        if dob > today:
            raise serializers.ValidationError({"date_of_birth": "Date cannot be in the future."})
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if not attrs.get("data_consent"):
            raise serializers.ValidationError({"data_consent": "Data consent is required to register."})
        if age < 18:
            if not attrs.get("guardian_consent") or not attrs.get("guardian_name"):
                raise serializers.ValidationError(
                    {"guardian_consent": "Under-18s need a guardian name and guardian consent."}
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data.pop("username"),
            email=validated_data.pop("email"),
            password=validated_data.pop("password"),
            first_name=validated_data.pop("first_name"),
            last_name=validated_data.pop("last_name"),
            phone=validated_data.pop("phone", ""),
            role=User.Role.YOUTH,
        )
        YouthProfile.objects.create(user=user, **validated_data)
        return user


class ProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    age = serializers.IntegerField(read_only=True)

    class Meta:
        model = YouthProfile
        fields = [
            "first_name", "last_name", "age", "date_of_birth", "gender", "county",
            "education_level", "skills", "interests",
        ]

