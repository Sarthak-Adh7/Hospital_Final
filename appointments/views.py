from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from .models import Appointment
from doctors.models import DoctorProfile
from datetime import date, datetime
from ml.appointment_predictor import predict_slot, predict_slots


@login_required
def patient_dashboard(request):
    if getattr(request.user, 'role', None) != 'patient':
        return redirect('accounts:dashboard')
    user = request.user

    upcoming = Appointment.objects.filter(
        patient=user,
        date__gte=date.today()
    ).exclude(
        status='cancelled'
    ).order_by(
        'date',
        'time_slot'
    )[:5]

    past_count = Appointment.objects.filter(
        patient=user,
        status='completed'
    ).count()

    cancelled_count = Appointment.objects.filter(
        patient=user,
        status='cancelled'
    ).count()

    total_count = Appointment.objects.filter(
        patient=user
    ).count()

    doctors = DoctorProfile.objects.filter(
        is_active=True
    )

    context = {
        'upcoming': upcoming,
        'past_count': past_count,
        'cancelled_count': cancelled_count,
        'total_count': total_count,
        'doctors': doctors,
    }

    return render(
        request,
        'appointments/patient_dashboard.html',
        context
    )


@login_required
def book_appointment(request):
    if getattr(request.user, 'role', None) != 'patient':
        return redirect('accounts:dashboard')
    doctors = DoctorProfile.objects.filter(
        is_active=True
    )

    time_slots = [
        "09:00 AM",
        "09:30 AM",
        "10:00 AM",
        "10:30 AM",
        "11:00 AM",
        "11:30 AM",
        "12:00 PM",
        "12:30 PM",
        "02:00 PM",
        "02:30 PM",
        "03:00 PM",
        "03:30 PM",
        "04:00 PM",
        "04:30 PM",
        "05:00 PM",
    ]

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        appt_date = request.POST.get('date')
        time_slot = request.POST.get('time_slot')
        symptoms = request.POST.get('symptoms', '')

        if not all([doctor_id, appt_date, time_slot]):
            messages.error(
                request,
                'Please fill in all required fields.'
            )

            return render(
                request,
                'appointments/book_appointment.html',
                {
                    'doctors': doctors,
                    'time_slots': time_slots,
                }
            )

        try:
            parsed_date = datetime.strptime(appt_date, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, 'Invalid appointment date.')
            return redirect('appointments:book_appointment')
        if parsed_date < date.today():
            messages.error(request, 'Appointments cannot be booked in the past.')
            return redirect('appointments:book_appointment')

        doctor = get_object_or_404(DoctorProfile, pk=doctor_id, is_active=True)

        try:
            time_slot = datetime.strptime(
                time_slot,
                "%I:%M %p"
            ).time()
        except ValueError:
            messages.error(
                request,
                'Invalid time slot.'
            )

            return render(
                request,
                'appointments/book_appointment.html',
                {
                    'doctors': doctors,
                    'time_slots': time_slots,
                }
            )

        doctor_load = Appointment.objects.filter(doctor=doctor, date=parsed_date).exclude(status__in=['cancelled', 'rejected']).count()
        existing_bookings = Appointment.objects.filter(doctor=doctor, date=parsed_date, time_slot=time_slot).exclude(status__in=['cancelled', 'rejected']).count()
        if existing_bookings:
            messages.error(request, 'That doctor is already booked at this time. Please choose another slot.')
            return redirect('appointments:book_appointment')
        prediction = predict_slot(parsed_date, time_slot, doctor_load, existing_bookings)

        Appointment.objects.create(
            patient=request.user,
            doctor=doctor,
            date=parsed_date,
            time_slot=time_slot,
            symptoms=symptoms,
            predicted_wait_time=prediction['wait_time'],
            status='pending'
        )

        messages.success(
            request,
            'Appointment booked successfully!'
        )

        return redirect(
            'appointments:appointment_history'
        )

    return render(
        request,
        'appointments/book_appointment.html',
        {
            'doctors': doctors,
            'time_slots': time_slots,
        }
    )


@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        patient=request.user
    )

    appointment.status = 'cancelled'
    appointment.save()

    messages.success(
        request,
        'Appointment cancelled.'
    )

    return redirect(
        'appointments:appointment_history'
    )


@login_required
def appointment_history(request):
    if getattr(request.user, 'role', None) != 'patient':
        return redirect('accounts:dashboard')
    appointments = Appointment.objects.filter(
        patient=request.user
    ).order_by(
        '-date',
        '-time_slot'
    )

    return render(
        request,
        'appointments/appointment_history.html',
        {
            'appointments': appointments
        }
    )


# =========================================================
# AI RECOMMENDED SLOTS
# =========================================================

@login_required
def recommended_slots_view(request):
    if getattr(request.user, 'role', None) != 'patient':
        return redirect('accounts:dashboard')
    doctors = DoctorProfile.objects.filter(is_active=True)
    slots = []
    selected_doctor_id = ''
    selected_date = ''
    symptoms = ''

    if request.method == 'POST':
        action = request.POST.get('action', 'find')
        doctor_id = request.POST.get('doctor')
        appt_date = request.POST.get('date')
        symptoms = (request.POST.get('symptoms') or '').strip()
        selected_doctor_id = doctor_id or ''
        selected_date = appt_date or ''

        if not doctor_id or not appt_date:
            messages.error(request, 'Please select a doctor and appointment date.')
        elif not symptoms:
            messages.error(request, 'Please enter the reason for your visit.')
        else:
            try:
                parsed_date = datetime.strptime(appt_date, '%Y-%m-%d').date()
            except ValueError:
                messages.error(request, 'Invalid appointment date.')
                return redirect('appointments:recommended_slots')
            if parsed_date < date.today():
                messages.error(request, 'AI recommendations cannot be generated for a past date.')
                return redirect('appointments:recommended_slots')
            doctor = get_object_or_404(DoctorProfile, pk=doctor_id, is_active=True)

            if action == 'book':
                selected_time = request.POST.get('time')
                try:
                    appointment_time = datetime.strptime(selected_time, "%H:%M").time()
                except (TypeError, ValueError):
                    messages.error(request, 'Invalid appointment time.')
                    return redirect('appointments:recommended_slots')

                existing = Appointment.objects.filter(
                    doctor=doctor, date=parsed_date, time_slot=appointment_time
                ).exclude(status__in=['cancelled', 'rejected']).exists()
                if existing:
                    messages.error(request, 'Sorry, this appointment slot was just booked. Please choose another slot.')
                    return redirect('appointments:recommended_slots')

                doctor_load = Appointment.objects.filter(
                    doctor=doctor, date=parsed_date
                ).exclude(status__in=['cancelled', 'rejected']).count()
                prediction = predict_slot(parsed_date, selected_time, doctor_load, 0)
                Appointment.objects.create(
                    patient=request.user,
                    doctor=doctor,
                    date=parsed_date,
                    time_slot=appointment_time,
                    symptoms=symptoms,
                    reason=symptoms[:255],
                    notes='Scheduled using AI Recommended Slots',
                    predicted_wait_time=prediction['wait_time'],
                    status='pending'
                )
                messages.success(
                    request,
                    f'Appointment booked successfully with Dr. {doctor.user.get_full_name()} on '
                    f'{parsed_date} at {appointment_time.strftime("%I:%M %p")}.'
                )
                return redirect('appointments:appointment_history')

            times = ['09:00','09:30','10:00','10:30','11:00','11:30','12:00','12:30','14:00','14:30','15:00','15:30','16:00','16:30','17:00']
            day_qs = Appointment.objects.filter(doctor=doctor, date=parsed_date).exclude(status__in=['cancelled', 'rejected'])
            booked_times = set(day_qs.values_list('time_slot', flat=True))
            doctor_load = len(booked_times)
            available_times = [t for t in times if datetime.strptime(t, "%H:%M").time() not in booked_times]
            predictions = predict_slots(parsed_date, available_times, doctor_load, [0] * len(available_times))
            slots = sorted(
                [{'time': t, **prediction} for t, prediction in zip(available_times, predictions)],
                key=lambda x: x['score'], reverse=True
            )[:5]

    return render(request, 'appointments/recommended_slots.html', {
        'doctors': doctors,
        'slots': slots,
        'selected_doctor_id': str(selected_doctor_id),
        'selected_date': selected_date,
        'symptoms': symptoms,
    })

# =========================================================
# DOCTOR APPOINTMENTS
# =========================================================

@login_required
def doctor_appointments(request):

    try:
        doctor = request.user.doctorprofile
    except:
        return redirect(
            'accounts:dashboard'
        )

    status_filter = request.GET.get(
        'status',
        ''
    )

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).order_by(
        '-date',
        'time_slot'
    )

    if status_filter:
        appointments = appointments.filter(
            status=status_filter
        )

    total = appointments.count()

    pending = Appointment.objects.filter(
        doctor=doctor,
        status='pending'
    ).count()

    confirmed = Appointment.objects.filter(
        doctor=doctor,
        status='confirmed'
    ).count()

    completed = Appointment.objects.filter(
        doctor=doctor,
        status='completed'
    ).count()

    return render(
        request,
        'doctors/appointments.html',
        {
            'appointments': appointments,
            'status_filter': status_filter,
            'total': total,
            'pending': pending,
            'confirmed': confirmed,
            'completed': completed,
        }
    )


@login_required
def mark_complete(request, pk):

    try:
        doctor = request.user.doctorprofile
    except:
        return redirect(
            'accounts:dashboard'
        )

    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        doctor=doctor
    )

    appointment.status = 'completed'
    appointment.save()

    messages.success(
        request,
        'Appointment marked as completed.'
    )

    return redirect(
        'appointments:doctor_appointments'
    )


@login_required
def accept_appointment(request, pk):

    try:
        doctor = request.user.doctorprofile
    except:
        return redirect(
            'accounts:dashboard'
        )

    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        doctor=doctor
    )

    appointment.status = 'confirmed'
    appointment.save()

    messages.success(
        request,
        'Appointment confirmed.'
    )

    return redirect(
        'appointments:doctor_appointments'
    )


@login_required
def reject_appointment(request, pk):

    try:
        doctor = request.user.doctorprofile
    except:
        return redirect(
            'accounts:dashboard'
        )

    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        doctor=doctor
    )

    appointment.status = 'rejected'
    appointment.save()

    messages.success(
        request,
        'Appointment rejected.'
    )

    return redirect(
        'appointments:doctor_appointments'
    )


# =========================================================
# PATIENT QUEUE
# =========================================================

@login_required
def patient_queue(request):

    try:
        doctor = request.user.doctorprofile
    except:
        return redirect(
            'accounts:dashboard'
        )

    today_appointments = Appointment.objects.filter(
        doctor=doctor,
        date=date.today(),
        status='confirmed'
    ).order_by(
        'time_slot'
    )

    return render(
        request,
        'appointments/patient_queue.html',
        {
            'appointments': today_appointments,
            'today': date.today(),
        }
    )