from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from datetime import date
from .models import DoctorProfile, Availability
from appointments.models import Appointment
import json


@login_required
def doctor_dashboard(request):
    try:
        doctor = request.user.doctorprofile
    except DoctorProfile.DoesNotExist:
        messages.error(request, 'Doctor profile not found.')
        return redirect('accounts:login')

    today = date.today()
    today_appointments = Appointment.objects.filter(
        doctor=doctor, date=today
    ).order_by('time_slot')

    pending_count = Appointment.objects.filter(doctor=doctor, status='pending').count()
    confirmed_count = Appointment.objects.filter(doctor=doctor, date=today, status='confirmed').count()
    completed_count = Appointment.objects.filter(doctor=doctor, status='completed').count()
    total_patients = Appointment.objects.filter(doctor=doctor).values('patient').distinct().count()

    hours = list(range(8, 21))
    hourly_counts = []
    for h in hours:
        count = today_appointments.filter(time_slot__hour=h).count()
        hourly_counts.append(count)

    recent = Appointment.objects.filter(doctor=doctor).order_by('-date', '-time_slot')[:5]

    context = {
        'doctor': doctor,
        'today': today,
        'today_appointments': today_appointments,
        'pending_count': pending_count,
        'confirmed_count': confirmed_count,
        'completed_count': completed_count,
        'total_patients': total_patients,
        'hours_labels': json.dumps([f"{h}:00" for h in hours]),
        'hourly_counts': json.dumps(hourly_counts),
        'recent': recent,
    }
    return render(request, 'doctors/dashboard.html', context)


@login_required
def set_availability(request):
    try:
        doctor = request.user.doctorprofile
    except DoctorProfile.DoesNotExist:
        return redirect('accounts:login')

    weekdays = [
        (0, 'Monday'), (1, 'Tuesday'), (2, 'Wednesday'),
        (3, 'Thursday'), (4, 'Friday'), (5, 'Saturday'), (6, 'Sunday')
    ]

    if request.method == 'POST':
        for day_num, _day_name in weekdays:
            is_available = request.POST.get(f'available_{day_num}') == 'on'
            start_time = request.POST.get(f'start_{day_num}', '09:00')
            end_time = request.POST.get(f'end_{day_num}', '17:00')
            Availability.objects.update_or_create(
                doctor=doctor, weekday=day_num,
                defaults={
                    'is_available': is_available,
                    'start_time': start_time,
                    'end_time': end_time,
                }
            )
        messages.success(request, 'Availability updated successfully!')
        return redirect('doctors:set_availability')

    availability_map = {av.weekday: av for av in Availability.objects.filter(doctor=doctor)}

    days_data = []
    for day_num, day_name in weekdays:
        av = availability_map.get(day_num)
        days_data.append({
            'num': day_num,
            'name': day_name,
            'is_available': av.is_available if av else (day_num < 5),
            'start_time': av.start_time.strftime('%H:%M') if av else '09:00',
            'end_time': av.end_time.strftime('%H:%M') if av else '17:00',
        })

    return render(request, 'doctors/availability.html', {
        'doctor': doctor,
        'days_data': days_data,
    })


@login_required
def patient_queue(request):
    try:
        doctor = request.user.doctorprofile
    except DoctorProfile.DoesNotExist:
        return redirect('accounts:login')

    today = date.today()
    queue_qs = Appointment.objects.filter(
        doctor=doctor, date=today, status='confirmed'
    ).order_by('time_slot')

    queue = []
    for idx, appt in enumerate(queue_qs, start=1):
        appt.queue_position = idx
        appt.estimated_wait = idx * 15
        queue.append(appt)

    total_wait = sum([a.estimated_wait for a in queue])
    avg_wait = total_wait // len(queue) if len(queue) > 0 else 0
    clear_minutes = len(queue) * 15

    return render(request, 'doctors/queue.html', {
        'queue': queue,
        'today': today,
        'avg_wait': avg_wait,
        'clear_minutes': clear_minutes,
    })
