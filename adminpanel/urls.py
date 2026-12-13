from django.urls import path
from . import views

app_name = 'adminpanel'

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='dashboard'),
    path('doctors/', views.manage_doctors, name='manage_doctors'),
    path('doctors/deactivate/<int:pk>/', views.deactivate_doctor, name='deactivate_doctor'),
    path('patients/', views.manage_patients, name='manage_patients'),
    path('resources/', views.manage_resources, name='manage_resources'),
    path('resources/admit/<int:pk>/', views.admit_patient, name='admit_patient'),
    path('resources/discharge/<int:pk>/', views.discharge_patient, name='discharge_patient'),
    path('analytics/', views.ai_analytics, name='ai_analytics'),
]

