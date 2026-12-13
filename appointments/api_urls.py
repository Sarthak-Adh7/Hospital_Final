from django.urls import path

from .api_views import AppointmentListCreateAPI

urlpatterns = [
    path("appointments/", AppointmentListCreateAPI.as_view(), name="api_appointments"),
]

