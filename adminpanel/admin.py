from django.contrib import admin

from .models import HospitalResource


@admin.register(HospitalResource)
class HospitalResourceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "resource_type", "is_occupied", "location")
    list_filter = ("resource_type", "is_occupied")
    search_fields = ("name", "location", "notes")
