# Generated for Nirman AI — Alert model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True
    dependencies = [
        ("inspections", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Alert",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("inspection", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="alerts", to="inspections.inspection")),
                ("alert_type", models.CharField(choices=[("CRITICAL_INSPECTION","Critical Inspection"),("HIGH_RISK","High Risk Detected"),("TASK_OVERDUE","Task Overdue")], default="CRITICAL_INSPECTION", max_length=30)),
                ("level",      models.CharField(choices=[("Critical","Critical"),("Warning","Warning"),("Info","Info")], default="Critical", max_length=10)),
                ("message",    models.TextField()),
                ("is_read",    models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "verbose_name": "Alert",
                "verbose_name_plural": "Alerts",
                "ordering": ["-created_at"],
            },
        ),
    ]
