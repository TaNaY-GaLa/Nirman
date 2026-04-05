"""
Nirman AI — Task Services
Auto-create workflow tasks from inspection results.
"""

import logging
from apps.tasks.models import Task

logger = logging.getLogger(__name__)


def create_task_from_inspection(inspection) -> Task:
    """
    Called from signal after an inspection is saved.
    Uses risk engine output already on the inspection.
    """
    notes_map = {
        "Critical": (
            f"URGENT: Risk={inspection.risk}/100. "
            f"Defect: {inspection.defect}. "
            f"Severity: {inspection.severity}. Immediate action required."
        ),
        "Moderate": (
            f"Risk={inspection.risk}/100. "
            f"Defect: {inspection.defect}. Schedule repair within deadline."
        ),
        "Low": (
            f"Risk={inspection.risk}/100. "
            f"Defect: {inspection.defect or 'none'}. Monitor and log."
        ),
    }

    # Map Nirman AI priority strings to Task.Priority choices
    priority_map = {
        "Critical": Task.Priority.CRITICAL,
        "Moderate": Task.Priority.MEDIUM,
        "Low":      Task.Priority.LOW,
    }

    task = Task.objects.create(
        inspection=inspection,
        assigned_to=_assign_role(inspection.priority),
        priority=priority_map.get(inspection.priority, Task.Priority.LOW),
        deadline=_deadline_datetime(inspection.deadline),
        notes=notes_map.get(inspection.priority, ""),
        status=Task.Status.PENDING,
    )

    logger.info(f"[TaskService] Task #{task.pk} created for Inspection #{inspection.pk}")
    return task


def update_task_status(task_id: int, new_status: str) -> Task:
    task = Task.objects.get(pk=task_id)
    task.status = new_status
    task.save(update_fields=["status", "updated_at"])
    return task


def get_overdue_tasks():
    from django.utils import timezone
    return Task.objects.filter(
        deadline__lt=timezone.now()
    ).exclude(status=Task.Status.RESOLVED)


# -----------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------

def _assign_role(priority: str) -> str:
    return {
        "Critical": "senior_engineer",
        "Moderate": "engineer",
        "Low":      "inspector",
    }.get(priority, "inspector")


def _deadline_datetime(deadline_str: str):
    """Convert '24 hrs' / '3 days' / '7 days' to a datetime."""
    from datetime import timedelta
    from django.utils import timezone

    mapping = {
        "24 hrs": timedelta(hours=24),
        "3 days": timedelta(days=3),
        "7 days": timedelta(days=7),
    }
    delta = mapping.get(deadline_str, timedelta(days=7))
    return timezone.now() + delta
