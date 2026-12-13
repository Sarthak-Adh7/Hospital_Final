# Generated manually for admin resources schema alignment

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("adminpanel", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="hospitalresource",
            old_name="type",
            new_name="resource_type",
        ),
        migrations.AlterField(
            model_name="hospitalresource",
            name="resource_type",
            field=models.CharField(
                choices=[
                    ("bed", "Bed"),
                    ("room", "Room"),
                    ("equipment", "Equipment"),
                ],
                default="bed",
                max_length=50,
            ),
        ),
        migrations.AlterField(
            model_name="hospitalresource",
            name="location",
            field=models.CharField(default="Ward A", max_length=100),
        ),
        migrations.AddField(
            model_name="hospitalresource",
            name="notes",
            field=models.TextField(blank=True),
        ),
    ]

