from django.conf import settings
from django.db import models


class HospitalResource(models.Model):
    name = models.CharField(max_length=100)
    resource_type = models.CharField(max_length=50, choices=[
        ('bed', 'Bed'), ('room', 'Room'), ('equipment', 'Equipment'),
    ], default='bed')
    is_occupied = models.BooleanField(default=False)
    location = models.CharField(max_length=100, default='Ward A')
    notes = models.TextField(blank=True)
    assigned_patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='assigned_hospital_resources', limit_choices_to={'role': 'patient'}
    )
    admitted_at = models.DateTimeField(null=True, blank=True)
    expected_discharge_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.resource_type})"
