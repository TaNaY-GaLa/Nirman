# Generated for Nirman AI — Inspection model

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Inspection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image",        models.ImageField(blank=True, null=True, upload_to="nirman/inspections/%Y/%m/%d/", help_text="Primary inspection photo")),
                ("before_image", models.ImageField(blank=True, null=True, upload_to="nirman/before/%Y/%m/%d/",      help_text="Pre-repair photograph")),
                ("after_image",  models.ImageField(blank=True, null=True, upload_to="nirman/after/%Y/%m/%d/",       help_text="Post-repair photograph")),
                ("defect",       models.CharField(default="Unknown", max_length=100, help_text="Primary defect")),
                ("all_defects",  models.JSONField(default=list, help_text="Full defect list from AI")),
                ("severity",     models.CharField(choices=[("Low","Low"),("Medium","Medium"),("High","High")], default="Low", max_length=10)),
                ("description",  models.TextField(blank=True)),
                ("confidence",   models.FloatField(default=0.0)),
                ("risk",         models.IntegerField(default=0, help_text="Risk score: High=90/Medium=60/Low=30")),
                ("priority",     models.CharField(choices=[("Low","Low"),("Moderate","Moderate"),("Critical","Critical")], default="Low", max_length=10)),
                ("deadline",     models.CharField(default="7 days", max_length=20)),
                ("status",       models.CharField(choices=[("Pending","Pending"),("Resolved","Resolved")], default="Pending", max_length=10)),
                ("latitude",     models.FloatField(blank=True, null=True)),
                ("longitude",    models.FloatField(blank=True, null=True)),
                ("location_name",models.CharField(blank=True, max_length=255)),
                ("notes",        models.TextField(blank=True)),
                ("source",       models.CharField(default="gemini", max_length=20)),
                ("created_at",   models.DateTimeField(auto_now_add=True)),
                ("updated_at",   models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Inspection",
                "verbose_name_plural": "Inspections",
                "ordering": ["-created_at"],
            },
        ),
    ]
