from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = [('patient', 'Patient'), ('doctor', 'Doctor'), ('admin', 'Admin')]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='patient')
    phone = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)

    def is_patient(self): return self.role == 'patient'
    def is_doctor(self): return self.role == 'doctor'
    def is_admin(self): return self.role == 'admin'


# Backwards-compatible alias for earlier code imports
User = CustomUser
