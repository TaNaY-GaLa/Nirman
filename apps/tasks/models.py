"""
Nirman AI — Task Model
Workflow tasks auto-created when an inspection is processed.
"""

from django.db import models
from apps.inspections.models import Inspection


class Task(models.Model):

    class Status(models.TextChoices):
        PENDING     = "PENDING",     "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED    = "RESOLVED",    "Resolved"
        OVERDUE     = "OVERDUE",     "Overdue"

    class Priority(models.TextChoices):
        LOW      = "LOW",      "Low"
        MEDIUM   = "MEDIUM",   "Medium"
        CRITICAL = "CRITICAL", "Critical"

    inspection = models.OneToOneField(
        Inspection,
        on_delete=models.CASCADE,
        related_name="task",
    )
    assigned_to = models.CharField(
        max_length=50,
        help_text="inspector / engineer / senior_engineer",
    )
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.LOW,
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
    )
    deadline = models.DateTimeField(
        help_text="Auto-set from inspection deadline",
    )
    notes      = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering            = ["-created_at"]
        verbose_name        = "Task"
        verbose_name_plural = "Tasks"

    def __str__(self):
        return f"Task #{self.pk} | {self.priority} | {self.status} → {self.assigned_to}"

    @property
    def is_overdue(self):
        from django.utils import timezone
        return (
            self.deadline < timezone.now()
            and self.status != self.Status.RESOLVED
        )
