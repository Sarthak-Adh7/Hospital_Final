from django.urls import path

from .api_views import HealthAPI

urlpatterns = [
    path("health/", HealthAPI.as_view(), name="api_health"),
]

