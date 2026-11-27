from rest_framework import serializers
from .models import Program, Enrollment

ACTIVE = [Enrollment.Status.APPLIED, Enrollment.Status.APPROVED, Enrollment.Status.COMPLETED]


class ProgramSerializer(serializers.ModelSerializer):
    spots_left = serializers.SerializerMethodField()

    class Meta:
        model = Program
        fields = [
            "id", "name", "program_type", "description",
            "start_date", "end_date", "capacity", "spots_left", "status",
        ]

    def get_spots_left(self, obj):
        taken = obj.enrollments.filter(status__in=ACTIVE).count()
        return max(obj.capacity - taken, 0)


class EnrollmentSerializer(serializers.ModelSerializer):
    program_name = serializers.CharField(source="program.name", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "program", "program_name", "status", "applied_at"]
