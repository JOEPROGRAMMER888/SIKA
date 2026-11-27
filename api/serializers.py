from rest_framework import serializers
from content.models import Post
from events.models import Event
from mentorship.models import MentorshipMatch, SessionLog


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ["id", "title", "slug", "kind", "summary", "body", "image", "published_at"]


class EventSerializer(serializers.ModelSerializer):
    spots_left = serializers.SerializerMethodField()
    registered = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = ["id", "title", "description", "venue", "start", "end",
                  "capacity", "spots_left", "registration_open", "registered"]

    def get_spots_left(self, obj):
        return max(obj.capacity - obj.registrations.count(), 0)

    def get_registered(self, obj):
        user = self.context["request"].user
        return bool(user.is_authenticated and obj.registrations.filter(youth__user=user).exists())


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SessionLog
        fields = ["date", "duration_minutes", "notes"]


class MatchSerializer(serializers.ModelSerializer):
    mentor = serializers.SerializerMethodField()
    expertise = serializers.CharField(source="mentor.expertise", read_only=True)
    sessions = SessionSerializer(many=True, read_only=True)

    class Meta:
        model = MentorshipMatch
        fields = ["id", "mentor", "expertise", "status", "start_date", "goals", "sessions"]

    def get_mentor(self, obj):
        return str(obj.mentor)
