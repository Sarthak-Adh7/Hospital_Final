from rest_framework import generics, permissions

from .models import DoctorProfile
from .serializers import DoctorProfileSerializer


class DoctorListAPI(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    queryset = DoctorProfile.objects.select_related("user").all()
    serializer_class = DoctorProfileSerializer

