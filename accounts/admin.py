from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Hospital Role", {"fields": ("role",)}),
    )
    list_display = (*UserAdmin.list_display, "role")
