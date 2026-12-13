from rest_framework import serializers

from .models import DoctorProfile


class DoctorProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = DoctorProfile
        fields = ["id", "username", "specialty", "bio", "room", "active"]

