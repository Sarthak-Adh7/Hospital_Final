from rest_framework import generics, permissions

from .models import Appointment
from .serializers import AppointmentSerializer


class AppointmentListCreateAPI(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        user = self.request.user
        # Patients see their own; doctors see assigned; admins see all.
        if getattr(user, "role", None) == "DOCTOR":
            return Appointment.objects.filter(doctor__user=user).select_related("patient", "doctor__user")
        if getattr(user, "role", None) == "ADMIN":
            return Appointment.objects.all().select_related("patient", "doctor__user")
        return Appointment.objects.filter(patient=user).select_related("patient", "doctor__user")

    def perform_create(self, serializer):
        serializer.save(patient=self.request.user)

