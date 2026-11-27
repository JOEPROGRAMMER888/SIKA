from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from youth.models import YouthProfile
from .models import Program, Enrollment
from .serializers import ProgramSerializer, EnrollmentSerializer, ACTIVE


class ProgramListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProgramSerializer
    queryset = Program.objects.filter(status=Program.Status.OPEN)


class ApplyView(APIView):
    def post(self, request, pk):
        profile = get_object_or_404(YouthProfile, user=request.user)
        program = get_object_or_404(Program, pk=pk, status=Program.Status.OPEN)

        if Enrollment.objects.filter(youth=profile, program=program).exists():
            return Response({"detail": "You have already applied to this program."},
                            status=status.HTTP_400_BAD_REQUEST)

        if program.enrollments.filter(status__in=ACTIVE).count() >= program.capacity:
            return Response({"detail": "Sorry, this program is full."},
                            status=status.HTTP_400_BAD_REQUEST)

        if profile.is_minor and not profile.guardian_consent:
            return Response({"detail": "Guardian consent is required."},
                            status=status.HTTP_403_FORBIDDEN)

        enrollment = Enrollment.objects.create(youth=profile, program=program)
        return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)


class MyEnrollmentsView(generics.ListAPIView):
    serializer_class = EnrollmentSerializer

    def get_queryset(self):
        return Enrollment.objects.filter(youth__user=self.request.user).select_related("program")
