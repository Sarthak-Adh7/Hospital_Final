from django.contrib import admin

from .models import Availability, DoctorProfile


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "specialty", "is_active", "max_patients_per_day", "years_experience", "consultation_fee")
    list_filter = ("is_active", "specialty")
    search_fields = ("user__username", "user__email", "specialty")


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ("id", "doctor", "weekday", "start_time", "end_time", "is_available")
    list_filter = ("weekday", "is_available")
