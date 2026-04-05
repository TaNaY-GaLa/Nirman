"""
Nirman AI — Alert Model
Auto-generated when a Critical inspection is created.
"""

from django.db import models
from apps.inspections.models import Inspection


class Alert(models.Model):

    class Level(models.TextChoices):
        CRITICAL = "Critical", "Critical"
        WARNING  = "Warning",  "Warning"
        INFO     = "Info",     "Info"

    class AlertType(models.TextChoices):
        CRITICAL_INSPECTION = "CRITICAL_INSPECTION", "Critical Inspection"
        HIGH_RISK           = "HIGH_RISK",           "High Risk Detected"
        TASK_OVERDUE        = "TASK_OVERDUE",        "Task Overdue"

    inspection = models.ForeignKey(
        Inspection,
        on_delete=models.CASCADE,
        related_name="alerts",
    )
    alert_type = models.CharField(
        max_length=30,
        choices=AlertType.choices,
        default=AlertType.CRITICAL_INSPECTION,
    )
    level = models.CharField(
        max_length=10,
        choices=Level.choices,
        default=Level.CRITICAL,
        help_text="Critical / Warning / Info",
    )
    message = models.TextField(help_text="Human-readable alert message")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering            = ["-created_at"]
        verbose_name        = "Alert"
        verbose_name_plural = "Alerts"

    def __str__(self):
        mark = "✓" if self.is_read else "!"
        return f"[{mark}] Alert #{self.pk} | {self.level} | Inspection #{self.inspection_id}"
