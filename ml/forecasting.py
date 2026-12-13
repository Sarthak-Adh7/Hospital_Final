from datetime import date, timedelta
from django.db.models import Count
from appointments.models import Appointment
from adminpanel.models import HospitalResource
from .bed_predictor import predict_next_day


def current_bed_state():
    beds = HospitalResource.objects.filter(resource_type='bed')
    total = beds.count()
    occupied = beds.filter(is_occupied=True).count()
    return total, occupied


def seven_day_bed_forecast(start=None):
    """Return one consistent hospital-wide forecast used by all admin pages."""
    start = start or date.today()
    total, occupied = current_bed_state()
    if total <= 0:
        return total, occupied, []
    end = start + timedelta(days=7)
    rows = (Appointment.objects.filter(date__gt=start, date__lte=end)
            .exclude(status__in=['cancelled', 'rejected'])
            .values('date').annotate(total=Count('id')))
    scheduled_map = {r['date']: r['total'] for r in rows}
    result = []
    forecast_occupied = occupied
    for i in range(1, 8):
        d = start + timedelta(days=i)
        outpatient = scheduled_map.get(d, 0)
        # Only a small share of outpatient activity is treated as possible admissions.
        scheduled_admissions = round(outpatient * 0.08)
        expected_discharges = round(forecast_occupied * 0.10)
        emergency_pressure = round(total * 0.02)
        forecast_occupied = predict_next_day(
            d.weekday(), total, forecast_occupied,
            scheduled_admissions, expected_discharges, emergency_pressure,
        )
        result.append({
            'date': d,
            'occupied': forecast_occupied,
            'percent': round(forecast_occupied / total * 100) if total else 0,
        })
    return total, occupied, result
