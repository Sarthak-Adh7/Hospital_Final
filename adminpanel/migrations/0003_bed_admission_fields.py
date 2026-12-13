from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('adminpanel', '0002_resource_type_notes'), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.AddField(model_name='hospitalresource', name='assigned_patient', field=models.ForeignKey(blank=True, limit_choices_to={'role': 'patient'}, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='assigned_hospital_resources', to=settings.AUTH_USER_MODEL)),
        migrations.AddField(model_name='hospitalresource', name='admitted_at', field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name='hospitalresource', name='expected_discharge_date', field=models.DateField(blank=True, null=True)),
    ]
