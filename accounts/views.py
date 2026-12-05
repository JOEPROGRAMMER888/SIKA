from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from youth.models import YouthProfile
from .serializers import RegisterSerializer, ProfileSerializer


class RegisterView(APIView):
    def post(self, request):
        return Response({'detail': 'Direct registration is disabled. Please submit a membership application.'}, status=403)

class _DisabledRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"detail": "Registered successfully. You can now log in.", "username": user.username},
            status=status.HTTP_201_CREATED,
        )


class MeView(generics.RetrieveAPIView):
    serializer_class = ProfileSerializer

    def get_object(self):
        return get_object_or_404(YouthProfile, user=self.request.user)

