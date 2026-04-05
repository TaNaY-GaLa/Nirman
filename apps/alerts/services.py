"""
Nirman AI — Alert Services
Auto-generate alerts for critical/high-risk inspections.
"""

import logging
from apps.alerts.models import Alert

logger = logging.getLogger(__name__)


def create_critical_alert(inspection) -> Alert:
    """
    Create a Critical-level alert for a Critical priority inspection.
    Called from signals.py on Inspection post_save.
    """
    defects_str = ", ".join(inspection.all_defects) if inspection.all_defects else "N/A"

    message = (
        f"CRITICAL INSPECTION — #{inspection.pk}\n"
        f"Defect: {inspection.defect}\n"
        f"All Defects: {defects_str}\n"
        f"Severity: {inspection.severity}\n"
        f"Risk Score: {inspection.risk}/100\n"
        f"Deadline: {inspection.deadline}\n"
        f"Description: {inspection.description}"
    )

    alert = Alert.objects.create(
        inspection=inspection,
        alert_type=Alert.AlertType.CRITICAL_INSPECTION,
        level=Alert.Level.CRITICAL,
        message=message,
        is_read=False,
    )
    logger.info(f"[AlertService] Critical alert #{alert.pk} created for Inspection #{inspection.pk}")
    return alert


def create_high_risk_alert(inspection) -> Alert:
    """
    Create a Warning-level alert for borderline high-risk inspections.
    """
    defects_str = ", ".join(inspection.all_defects) if inspection.all_defects else "N/A"

    message = (
        f"HIGH RISK DETECTED — Inspection #{inspection.pk}\n"
        f"Defect: {inspection.defect}\n"
        f"Risk Score: {inspection.risk}/100\n"
        f"Priority: {inspection.priority}\n"
        f"Defects: {defects_str}"
    )

    alert = Alert.objects.create(
        inspection=inspection,
        alert_type=Alert.AlertType.HIGH_RISK,
        level=Alert.Level.WARNING,
        message=message,
        is_read=False,
    )
    logger.info(f"[AlertService] High-risk alert #{alert.pk} created for Inspection #{inspection.pk}")
    return alert


def create_overdue_alert(task) -> Alert:
    """Create an alert when a task goes past its deadline."""
    message = (
        f"TASK OVERDUE — Task #{task.pk}\n"
        f"Inspection #{task.inspection_id}\n"
        f"Assigned to: {task.assigned_to}\n"
        f"Priority: {task.priority}\n"
        f"Deadline was: {task.deadline.strftime('%Y-%m-%d %H:%M')}\n"
        f"Status: {task.status}"
    )

    return Alert.objects.create(
        inspection=task.inspection,
        alert_type=Alert.AlertType.TASK_OVERDUE,
        level=Alert.Level.WARNING,
        message=message,
        is_read=False,
    )


def mark_alert_read(alert_id: int) -> Alert:
    alert = Alert.objects.get(pk=alert_id)
    alert.is_read = True
    alert.save(update_fields=["is_read"])
    return alert


def get_unread_alerts():
    return Alert.objects.filter(is_read=False)

