from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('book/', views.book_appointment, name='book_appointment'),
    path('cancel/<int:pk>/', views.cancel_appointment, name='cancel_appointment'),
    path('history/', views.appointment_history, name='appointment_history'),
    path('recommended-slots/', views.recommended_slots_view, name='recommended_slots'),
    path('doctor/', views.doctor_appointments, name='doctor_appointments'),
    path('accept/<int:pk>/', views.accept_appointment, name='accept_appointment'),
    path('reject/<int:pk>/', views.reject_appointment, name='reject_appointment'),
    path('complete/<int:pk>/', views.mark_complete, name='mark_complete'),
    path('queue/', views.patient_queue, name='patient_queue'),
]
