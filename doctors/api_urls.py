from django.urls import path

from .api_views import DoctorListAPI

urlpatterns = [
    path("doctors/", DoctorListAPI.as_view(), name="api_doctors"),
]

