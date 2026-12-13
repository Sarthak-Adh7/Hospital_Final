from django.urls import path
from . import views

app_name = 'doctors'

urlpatterns = [
    path('dashboard/', views.doctor_dashboard, name='dashboard'),
    path('availability/', views.set_availability, name='set_availability'),
    path('queue/', views.patient_queue, name='patient_queue'),
]

