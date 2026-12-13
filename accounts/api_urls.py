from django.urls import path

from .api_views import LoginAPI, RegisterAPI

urlpatterns = [
    path("login/", LoginAPI.as_view(), name="api_login"),
    path("register/", RegisterAPI.as_view(), name="api_register"),
]

