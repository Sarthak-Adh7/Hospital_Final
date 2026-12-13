from django.db.models import Avg, Count, Q
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from functools import wraps
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from datetime import date, timedelta
from ml.forecasting import seven_day_bed_forecast
from .models import HospitalResource
from doctors.models import DoctorProfile
from appointments.models import Appointment
import json

User = get_user_model()


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'admin':
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    total_doctors = DoctorProfile.objects.filter(is_active=True).count()
    total_patients = User.objects.filter(role='patient').count()
    total_appointments_today = Appointment.objects.filter(date=date.today()).count()
    total_beds, occupied_beds, bed_forecast = seven_day_bed_forecast()
    available_beds = total_beds - occupied_beds
    pending_appointments = Appointment.objects.filter(status='pending').count()
    recent_appointments = Appointment.objects.select_related('patient', 'doctor__user').order_by('-created_at')[:10]

    hours = list(range(8, 21))
    today_rows = Appointment.objects.filter(date=date.today()).values('time_slot')
    hour_counts = {}
    for row in today_rows:
        h = row['time_slot'].hour
        hour_counts[h] = hour_counts.get(h, 0) + 1
    inflow = [hour_counts.get(h, 0) for h in hours]

    # Shared forecast service keeps dashboard and AI Analytics consistent.
    bed_labels = [row['date'].strftime('%b %d') for row in bed_forecast]
    bed_data = [row['occupied'] for row in bed_forecast]

    doctors = list(DoctorProfile.objects.filter(is_active=True).select_related('user').annotate(
        recent_count=Count('appointments', filter=Q(appointments__date__gte=date.today()-timedelta(days=30)))
    )[:6])
    doctor_labels = [f"Dr. {d.user.last_name or d.user.username}" for d in doctors]
    doctor_counts = [d.recent_count for d in doctors]

    context = {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments_today': total_appointments_today,
        'total_beds': total_beds,
        'occupied_beds': occupied_beds,
        'available_beds': available_beds,
        'pending_appointments': pending_appointments,
        'recent_appointments': recent_appointments,
        'inflow_labels': json.dumps([f"{h}:00" for h in hours]),
        'inflow_data': json.dumps(inflow),
        'bed_labels': json.dumps(bed_labels),
        'bed_data': json.dumps(bed_data),
        'doctor_labels': json.dumps(doctor_labels),
        'doctor_counts': json.dumps(doctor_counts),
    }
    return render(request, 'adminpanel/dashboard.html', context)


@admin_required
def manage_doctors(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '').strip()
        specialty = request.POST.get('specialty', 'General Medicine')
        years_experience = int(request.POST.get('years_experience', 5) or 5)
        consultation_fee = request.POST.get('consultation_fee', 500) or 500

        if not (first_name and last_name and email and password):
            messages.error(request, 'Please fill all required fields.')
            return redirect('adminpanel:manage_doctors')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
        else:
            base_username = email.split('@')[0]
            username = base_username
            suffix = 1
            while User.objects.filter(username=username).exists():
                username = f'{base_username}{suffix}'
                suffix += 1
            user = User.objects.create_user(
                username=username, email=email, password=password,
                first_name=first_name, last_name=last_name, role='doctor'
            )
            DoctorProfile.objects.create(
                user=user, specialty=specialty,
                years_experience=years_experience,
                consultation_fee=consultation_fee,
            )
            messages.success(request, f'Dr. {first_name} {last_name} added successfully!')
        return redirect('adminpanel:manage_doctors')

    doctors = DoctorProfile.objects.select_related('user').all()
    for d in doctors:
        d.today_patients = Appointment.objects.filter(doctor=d, date=date.today()).count()

    specialties = [
        'Cardiology', 'Neurology', 'Pediatrics', 'Orthopedics',
        'General Medicine', 'Dermatology', 'Psychiatry', 'Oncology'
    ]
    return render(request, 'adminpanel/doctors.html', {
        'doctors': doctors,
        'specialties': specialties,
    })


@admin_required
def deactivate_doctor(request, pk):
    doctor = get_object_or_404(DoctorProfile, pk=pk)
    doctor.is_active = not doctor.is_active
    doctor.save()
    status = 'activated' if doctor.is_active else 'deactivated'
    messages.success(request, f'Doctor {status} successfully.')
    return redirect('adminpanel:manage_doctors')


@admin_required
def manage_patients(request):
    query = (request.GET.get('q', '') or '').strip()
    patients = User.objects.filter(role='patient')
    if query:
        patients = patients.filter(
            first_name__icontains=query
        ) | User.objects.filter(role='patient', last_name__icontains=query) | User.objects.filter(role='patient', email__icontains=query)

    patient_data = []
    for p in patients:
        total_apts = Appointment.objects.filter(patient=p).count()
        last_apt = Appointment.objects.filter(patient=p).order_by('-date').first()
        patient_data.append({
            'user': p,
            'total_appointments': total_apts,
            'last_visit': last_apt.date if last_apt else None,
        })

    return render(request, 'adminpanel/patients.html', {
        'patient_data': patient_data,
        'query': query,
        'total': len(patient_data),
    })


@admin_required
def manage_resources(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        resource_type = request.POST.get('resource_type', 'bed')
        location = request.POST.get('location', 'Ward A').strip() or 'Ward A'
        notes = request.POST.get('notes', '').strip()
        if not name:
            messages.error(request, 'Name is required.')
            return redirect('adminpanel:manage_resources')
        HospitalResource.objects.create(name=name, resource_type=resource_type, location=location, notes=notes)
        messages.success(request, f'{name} added successfully!')
        return redirect('adminpanel:manage_resources')

    resources = HospitalResource.objects.select_related('assigned_patient').all().order_by('resource_type', 'name')
    beds = resources.filter(resource_type='bed')
    total_beds = beds.count()
    occupied_beds = beds.filter(is_occupied=True).count()
    patients = User.objects.filter(role='patient', is_active=True).order_by('first_name', 'last_name', 'username')
    return render(request, 'adminpanel/resources.html', {
        'resources': resources, 'patients': patients,
        'total': total_beds, 'occupied': occupied_beds, 'available': total_beds - occupied_beds,
        'occupancy_pct': round(occupied_beds / total_beds * 100) if total_beds else 0,
    })


@require_POST
@admin_required
def admit_patient(request, pk):
    bed = get_object_or_404(HospitalResource, pk=pk, resource_type='bed')
    if bed.is_occupied:
        messages.error(request, f'{bed.name} is already occupied.')
        return redirect('adminpanel:manage_resources')
    patient = get_object_or_404(User, pk=request.POST.get('patient'), role='patient', is_active=True)
    if HospitalResource.objects.filter(resource_type='bed', is_occupied=True, assigned_patient=patient).exists():
        messages.error(request, 'This patient is already assigned to an occupied bed.')
        return redirect('adminpanel:manage_resources')
    discharge = request.POST.get('expected_discharge_date') or None
    bed.is_occupied = True
    bed.assigned_patient = patient
    bed.admitted_at = timezone.now()
    bed.expected_discharge_date = discharge
    bed.save(update_fields=['is_occupied', 'assigned_patient', 'admitted_at', 'expected_discharge_date'])
    messages.success(request, f'{patient.get_full_name() or patient.username} admitted to {bed.name}.')
    return redirect('adminpanel:manage_resources')


@require_POST
@admin_required
def discharge_patient(request, pk):
    bed = get_object_or_404(HospitalResource, pk=pk, resource_type='bed')
    patient_name = bed.assigned_patient.get_full_name() if bed.assigned_patient else 'Patient'
    bed.is_occupied = False
    bed.assigned_patient = None
    bed.admitted_at = None
    bed.expected_discharge_date = None
    bed.save(update_fields=['is_occupied', 'assigned_patient', 'admitted_at', 'expected_discharge_date'])
    messages.success(request, f'{patient_name or "Patient"} discharged and {bed.name} is available again.')
    return redirect('adminpanel:manage_resources')


@admin_required
def ai_analytics(request):
    doctors = DoctorProfile.objects.filter(is_active=True).select_related('user')
    selected_doctor = None
    selected_id = request.GET.get('doctor')
    if selected_id:
        selected_doctor = doctors.filter(pk=selected_id).first()
    if selected_doctor is None:
        selected_doctor = doctors.first()

    hours = list(range(8, 21))
    selected_qs = Appointment.objects.none()
    if selected_doctor:
        selected_qs = Appointment.objects.filter(doctor=selected_doctor)

    # Selected-doctor hourly activity for today.
    selected_today = list(selected_qs.filter(date=date.today()).values_list('time_slot', flat=True))
    selected_hour_counts = {}
    for t in selected_today:
        selected_hour_counts[t.hour] = selected_hour_counts.get(t.hour, 0) + 1
    inflow = [selected_hour_counts.get(h, 0) for h in hours]
    peak_hour = hours[inflow.index(max(inflow))] if any(inflow) else None
    last_30_start = date.today() - timedelta(days=30)
    doctor_30_count = selected_qs.filter(date__gte=last_30_start).exclude(status__in=['cancelled', 'rejected']).count()
    avg_wait = selected_qs.filter(predicted_wait_time__gt=0).aggregate(avg=Avg('predicted_wait_time'))['avg'] or 0
    upcoming_count = selected_qs.filter(date__gte=date.today()).exclude(status__in=['cancelled', 'rejected', 'completed']).count()

    total_beds, occupied_beds, bed_forecast = seven_day_bed_forecast()
    bed_labels = [row['date'].strftime('%b %d') for row in bed_forecast]
    bed_data = [row['occupied'] for row in bed_forecast]
    bed_percentages = [row['percent'] for row in bed_forecast]

    comparison = Appointment.objects.filter(
        doctor__in=doctors, date__gte=last_30_start
    ).exclude(status__in=['cancelled', 'rejected']).values('doctor_id').annotate(total=Count('id'))
    comparison_map = {row['doctor_id']: row['total'] for row in comparison}
    doctor_labels = [f"Dr. {d.user.get_full_name() or d.user.username}" for d in doctors]
    doctor_counts = [comparison_map.get(d.id, 0) for d in doctors]

    context = {
        'doctors': doctors,
        'selected_doctor': selected_doctor,
        'inflow_labels': json.dumps([f"{h}:00" for h in hours]),
        'inflow_data': json.dumps(inflow),
        'bed_labels': json.dumps(bed_labels),
        'bed_data': json.dumps(bed_data),
        'doctor_labels': json.dumps(doctor_labels),
        'doctor_counts': json.dumps(doctor_counts),
        'peak_hour': f"{peak_hour}:00" if peak_hour is not None else 'No visits yet',
        'doctor_30_count': doctor_30_count,
        'avg_wait': round(avg_wait),
        'upcoming_count': upcoming_count,
        'tomorrow_beds': bed_data[0] if bed_data else 0,
        'tomorrow_bed_pct': round((bed_data[0] / total_beds) * 100) if bed_data and total_beds else 0,
        'total_beds': total_beds,
        'occupied_beds': occupied_beds,
        'bed_forecast': bed_forecast,
    }
    return render(request, 'adminpanel/ai_analytics.html', context)
