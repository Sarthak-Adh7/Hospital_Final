from django.db import models
from accounts.models import CustomUser

SPECIALTY_CHOICES = [
    ('Cardiology', 'Cardiology'),
    ('Neurology', 'Neurology'),
    ('Pediatrics', 'Pediatrics'),
    ('Orthopedics', 'Orthopedics'),
    ('General Medicine', 'General Medicine'),
    ('Dermatology', 'Dermatology'),
    ('Psychiatry', 'Psychiatry'),
    ('Oncology', 'Oncology'),
]

WEEKDAY_CHOICES = [
    (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'),
    (3, 'Thursday'), (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday')
]

class DoctorProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='doctorprofile')
    specialty = models.CharField(max_length=100, choices=SPECIALTY_CHOICES, default='General Medicine')
    bio = models.TextField(default='Experienced medical professional.')
    max_patients_per_day = models.IntegerField(default=20)
    years_experience = models.IntegerField(default=5)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=500.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialty}"


class Availability(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE, related_name="availability")
    weekday = models.IntegerField(choices=WEEKDAY_CHOICES)
    start_time = models.TimeField(default='09:00')
    end_time = models.TimeField(default='17:00')
    is_available = models.BooleanField(default=True)

    class Meta:
        unique_together = ['doctor', 'weekday']

    def __str__(self):
        return f"{self.doctor} - {self.get_weekday_display()}"
