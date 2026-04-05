"""
Nirman AI — Django Signals
Auto-trigger alerts when a Critical inspection is saved.
"""

import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.inspections.models import Inspection
from apps.alerts.services import create_critical_alert, create_high_risk_alert

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Inspection)
def inspection_post_save(sender, instance, created, **kwargs):
    """
    Fires on Inspection CREATE only.
    Generates alert if priority is Critical or risk >= 70 (borderline).
    """
    if not created:
        return

    try:
        if instance.priority == Inspection.Priority.CRITICAL:
            create_critical_alert(instance)
            logger.info(f"[Signal] Critical alert created for Inspection #{instance.pk}")

        elif instance.priority == Inspection.Priority.MODERATE and instance.risk >= 70:
            create_high_risk_alert(instance)
            logger.info(f"[Signal] High-risk alert created for Inspection #{instance.pk}")

    except Exception as exc:
        logger.error(
            f"[Signal] Alert creation failed for Inspection #{instance.pk}: {exc}"
        )
