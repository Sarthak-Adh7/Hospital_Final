# MediAI ML module

This college-demo project uses two Random Forest regression models trained on reproducible **synthetic hospital operations data** because no real hospital dataset is bundled with the application.

- `appointment_model.joblib`: predicts expected wait time and slot load from weekday, time, doctor daily workload and existing bookings.
- `bed_occupancy_model.joblib`: predicts next-day occupied beds from weekday, capacity, current occupancy, scheduled admissions, expected discharges and emergency pressure.
- `generate_data.py`: regenerates the synthetic CSV datasets with a fixed random seed.
- `train_models.py`: trains/evaluates both models and writes `models/metrics.json`.
- `appointment_predictor.py` / `bed_predictor.py`: small inference helpers used by Django views.

To retrain:

```bash
python ml/generate_data.py
python ml/train_models.py
```

The UI never presents randomly generated numbers as live AI predictions. Randomness remains only in the explicit synthetic/demo-data generators.
