from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient",
            "doctor",
            "date",
            "time_slot",
            "status",
            "reason",
            "predicted_wait_time",
            "created_at",
        ]
        read_only_fields = ["patient", "created_at"]

