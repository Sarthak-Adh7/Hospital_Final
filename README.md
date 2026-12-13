# MediAI Hospital Management System

Django college project with Patient, Doctor and Admin workflows plus two trained ML features: appointment-slot/wait-time recommendations and 7-day bed-occupancy forecasting.

## Clean setup (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A Django superuser is recognized as an Admin by the MediAI login flow. Public registration always creates a Patient; Doctors are normally created by Admin.

## Optional presentation/demo data

After `migrate`, run:

```bash
python manage.py seed_demo
```

This command is repeat-safe and creates **synthetic demonstration data only**. It does not create an Admin.

- Doctors: `doctor1`, `doctor2`, `doctor3`
- Patients: `patient1` through `patient6`
- Demo password: `Demo123!`
- 10 demo beds (2 occupied)
- Deliberately varied doctor workloads plus historical/upcoming appointments

Create the Admin separately with `python manage.py createsuperuser`.

## ML design

- Appointment Random Forest predicts expected wait time and slot load; Find Slots batches all available times into one model call.
- Bed Random Forest predicts next-day **occupancy percentage**, then converts that percentage to the hospital's real current bed capacity. This supports small demo hospitals as well as larger capacities.
- Current occupied/available beds always come from Django database records. The model forecasts future occupancy; it never decides whether a bed is currently occupied.
- Synthetic training datasets and saved metrics are under `ml/data/` and `ml/models/`.

Retrain reproducibly with:

```bash
python ml/generate_data.py
python ml/train_models.py
```

## Final test flow

1. Admin creates/logs in; create doctors manually or use `seed_demo`.
2. Patient books a normal appointment and an AI-recommended appointment.
3. Doctor reviews appointments and availability.
4. Admin switches doctors in AI Analytics and confirms workload changes.
5. Admin checks Resources, admits/discharges a patient, and confirms factual occupancy changes.
6. Admin checks that the 7-day forecast uses the same total bed count and responds to occupancy changes.

Predictions are estimates based on synthetic hospital activity for this academic demonstration; they are not clinical advice.
