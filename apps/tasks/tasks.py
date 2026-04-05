"""
Nirman AI — Celery Async Tasks
POST /api/inspect/ returns immediately; AI processing runs here.
"""

import logging
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_inspection_task(self, inspection_id: int):
    """
    Background task triggered after the initial Inspection record is saved.

    Steps:
      1. Fetch inspection
      2. Run Gemini AI on uploaded image
      3. Calculate risk, priority, deadline
      4. Update inspection
      5. Create alert if Critical
    """
    from apps.inspections.models import Inspection
    from apps.inspections.utils import calculate_risk_score
    from apps.ai_engine.gemini import analyze_image
    from apps.alerts.services import create_critical_alert, create_high_risk_alert

    try:
        inspection = Inspection.objects.get(pk=inspection_id)
    except Inspection.DoesNotExist:
        logger.error(f"[TASK] Inspection #{inspection_id} not found. Aborting.")
        return

    logger.info(f"[TASK] Starting AI processing for Inspection #{inspection_id}")

    # ------------------------------------------------------------------
    # STEP 1: Gemini AI
    # ------------------------------------------------------------------
    if inspection.image:
        try:
            ai_output = analyze_image(inspection.image.path)

            inspection.defect      = (
                ai_output["defects"][0].replace("_", " ").title()
                if ai_output.get("defects") else "Unknown"
            )
            inspection.all_defects = ai_output.get("defects", [])
            inspection.severity    = ai_output.get("severity", "Low")
            inspection.description = ai_output.get("description", "")
            inspection.confidence  = float(ai_output.get("confidence", 0.0))

            logger.info(f"[TASK] Gemini OK for #{inspection_id}: {ai_output}")

        except Exception as exc:
            logger.error(f"[TASK] Gemini failed for #{inspection_id}: {exc}. Using fallback.")
            inspection.defect      = "Unknown"
            inspection.all_defects = []
            inspection.severity    = "Low"
            inspection.description = "AI analysis failed. Manual review required."
            inspection.confidence  = 0.0

    # ------------------------------------------------------------------
    # STEP 2: Risk engine
    # ------------------------------------------------------------------
    risk = calculate_risk_score(
        severity=inspection.severity,
        defects=inspection.all_defects,
    )

    inspection.risk     = risk["risk_score"]
    inspection.priority = risk["priority"]
    inspection.deadline = risk["deadline"]
    inspection.save()

    logger.info(
        f"[TASK] Inspection #{inspection_id} updated: "
        f"risk={inspection.risk}, priority={inspection.priority}"
    )

    # ------------------------------------------------------------------
    # STEP 3: Alerts
    # ------------------------------------------------------------------
    try:
        if inspection.priority == "Critical":
            create_critical_alert(inspection)
        elif inspection.priority == "Moderate" and inspection.risk >= 70:
            create_high_risk_alert(inspection)
    except Exception as exc:
        logger.error(f"[TASK] Alert creation failed for #{inspection_id}: {exc}")

    return {
        "inspection_id": inspection_id,
        "priority":      inspection.priority,
        "risk":          inspection.risk,
    }


@shared_task
def check_overdue_tasks_task():
    """Periodic Celery Beat task — run every hour to flag overdue tasks."""
    from apps.tasks.services import get_overdue_tasks
    from apps.tasks.models import Task
    from apps.alerts.services import create_overdue_alert

    overdue = get_overdue_tasks()
    count = 0
    for task in overdue:
        if task.status != Task.Status.OVERDUE:
            task.status = Task.Status.OVERDUE
            task.save(update_fields=["status", "updated_at"])
            try:
                create_overdue_alert(task)
                count += 1
            except Exception as exc:
                logger.error(f"[BEAT] Overdue alert failed for task #{task.pk}: {exc}")

    logger.info(f"[BEAT] Overdue check done — {count} tasks flagged.")
    return {"overdue_marked": count}
