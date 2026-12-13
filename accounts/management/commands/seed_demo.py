from datetime import date, timedelta, time
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from doctors.models import DoctorProfile, Availability
from appointments.models import Appointment
from adminpanel.models import HospitalResource
from ml.appointment_predictor import predict_slot

User = get_user_model()
PASSWORD = 'Demo123!'

class Command(BaseCommand):
    help = 'Create repeat-safe synthetic demo data (does not create an admin).'

    def handle(self, *args, **options):
        doctors = [
            ('doctor1','Ava','Morgan','Cardiology',9,8),
            ('doctor2','Noah','Chen','Neurology',7,5),
            ('doctor3','Maya','Patel','General Medicine',6,2),
        ]
        profiles=[]
        for username, first, last, specialty, years, _ in doctors:
            u,_=User.objects.get_or_create(username=username, defaults={'email':f'{username}@demo.local','first_name':first,'last_name':last,'role':'doctor'})
            u.role='doctor'; u.first_name=first; u.last_name=last; u.email=f'{username}@demo.local'; u.set_password(PASSWORD); u.save()
            dp,_=DoctorProfile.objects.update_or_create(user=u, defaults={'specialty':specialty,'years_experience':years,'consultation_fee':500,'is_active':True})
            profiles.append(dp)
            for wd in range(7):
                Availability.objects.update_or_create(doctor=dp, weekday=wd, defaults={'start_time':time(9),'end_time':time(17),'is_available':wd<5})
        patients=[]
        for i in range(1,7):
            username=f'patient{i}'
            u,_=User.objects.get_or_create(username=username, defaults={'email':f'{username}@demo.local','first_name':'Demo','last_name':f'Patient {i}','role':'patient'})
            u.role='patient'; u.email=f'{username}@demo.local'; u.set_password(PASSWORD); u.save(); patients.append(u)
        # Ten beds; exactly two occupied, with real patient assignments.
        for i in range(1,11):
            HospitalResource.objects.update_or_create(name=f'Demo Bed {i:02d}', defaults={'resource_type':'bed','location':'Demo Ward','notes':'Synthetic demo resource'})
        for bed in HospitalResource.objects.filter(name__startswith='Demo Bed'):
            bed.is_occupied=False; bed.assigned_patient=None; bed.admitted_at=None; bed.expected_discharge_date=None; bed.save()
        for bed, patient in zip(HospitalResource.objects.filter(name__in=['Demo Bed 01','Demo Bed 02']).order_by('name'), patients[:2]):
            bed.is_occupied=True; bed.assigned_patient=patient; bed.save()
        # Rebuild only demo appointments, with intentionally different workloads.
        Appointment.objects.filter(notes='Synthetic demo appointment').delete()
        slots=[time(9),time(9,30),time(10),time(10,30),time(11),time(14),time(14,30),time(15)]
        workload=[8,5,2]
        for di,(doctor,count) in enumerate(zip(profiles,workload)):
            for n in range(count):
                d=date.today()-timedelta(days=(n%6)+1)
                slot=slots[n%len(slots)]
                patient=patients[(n+di)%len(patients)]
                wait=predict_slot(d,slot,count,0)['wait_time']
                Appointment.objects.create(patient=patient,doctor=doctor,date=d,time_slot=slot,status='completed',symptoms='Synthetic demo visit',reason='Synthetic demo visit',notes='Synthetic demo appointment',predicted_wait_time=wait)
            # Upcoming records for charts/testing
            for n in range(max(1,count//3)):
                d=date.today()+timedelta(days=n+1)
                slot=slots[(n+di+3)%len(slots)]
                patient=patients[(n+di+2)%len(patients)]
                wait=predict_slot(d,slot,count,0)['wait_time']
                Appointment.objects.create(patient=patient,doctor=doctor,date=d,time_slot=slot,status='confirmed',symptoms='Synthetic demo follow-up',reason='Synthetic demo follow-up',notes='Synthetic demo appointment',predicted_wait_time=wait)
        self.stdout.write(self.style.SUCCESS('Synthetic demo data ready (repeat-safe).'))
        self.stdout.write('Doctors: doctor1, doctor2, doctor3')
        self.stdout.write('Patients: patient1 ... patient6')
        self.stdout.write(f'Demo password for all doctor/patient accounts: {PASSWORD}')
        self.stdout.write('Admin is NOT seeded. Create it with: python manage.py createsuperuser')
