# Generated manually for doctor/admin panel schema alignment

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("doctors", "0002_rename_availabilityslot_availability_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="doctorprofile",
            name="user",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="doctorprofile",
                to="accounts.customuser",
            ),
        ),
        migrations.AlterField(
            model_name="doctorprofile",
            name="specialty",
            field=models.CharField(
                choices=[
                    ("Cardiology", "Cardiology"),
                    ("Neurology", "Neurology"),
                    ("Pediatrics", "Pediatrics"),
                    ("Orthopedics", "Orthopedics"),
                    ("General Medicine", "General Medicine"),
                    ("Dermatology", "Dermatology"),
                    ("Psychiatry", "Psychiatry"),
                    ("Oncology", "Oncology"),
                ],
                default="General Medicine",
                max_length=100,
            ),
        ),
        migrations.AlterField(
            model_name="doctorprofile",
            name="bio",
            field=models.TextField(default="Experienced medical professional."),
        ),
        migrations.RemoveField(
            model_name="doctorprofile",
            name="room",
        ),
        migrations.RenameField(
            model_name="doctorprofile",
            old_name="active",
            new_name="is_active",
        ),
        migrations.AddField(
            model_name="doctorprofile",
            name="years_experience",
            field=models.IntegerField(default=5),
        ),
        migrations.AddField(
            model_name="doctorprofile",
            name="consultation_fee",
            field=models.DecimalField(decimal_places=2, default=500.00, max_digits=8),
        ),
        migrations.RenameField(
            model_name="availability",
            old_name="day_of_week",
            new_name="weekday",
        ),
        migrations.AlterField(
            model_name="availability",
            name="start_time",
            field=models.TimeField(default="09:00"),
        ),
        migrations.AlterField(
            model_name="availability",
            name="end_time",
            field=models.TimeField(default="17:00"),
        ),
        migrations.AddField(
            model_name="availability",
            name="is_available",
            field=models.BooleanField(default=True),
        ),
        migrations.AlterUniqueTogether(
            name="availability",
            unique_together={("doctor", "weekday")},
        ),
        migrations.AlterModelOptions(
            name="availability",
            options={},
        ),
    ]

