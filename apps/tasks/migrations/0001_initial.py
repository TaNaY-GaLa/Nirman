# Generated for Nirman AI — Task model

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True
    dependencies = [
        ("inspections", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Task",
            fields=[
                ("id",          models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("inspection",  models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="task", to="inspections.inspection")),
                ("assigned_to", models.CharField(max_length=50)),
                ("priority",    models.CharField(choices=[("LOW","Low"),("MEDIUM","Medium"),("CRITICAL","Critical")], default="LOW", max_length=10)),
                ("status",      models.CharField(choices=[("PENDING","Pending"),("IN_PROGRESS","In Progress"),("RESOLVED","Resolved"),("OVERDUE","Overdue")], default="PENDING", max_length=15)),
                ("deadline",    models.DateTimeField()),
                ("notes",       models.TextField(blank=True)),
                ("created_at",  models.DateTimeField(auto_now_add=True)),
                ("updated_at",  models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Task",
                "verbose_name_plural": "Tasks",
                "ordering": ["-created_at"],
            },
        ),
    ]
