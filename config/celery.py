"""
Nirman AI — Celery Configuration
"""

import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("nirman_ai")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# Periodic tasks (Celery Beat)
from celery.schedules import crontab

app.conf.beat_schedule = {
    "check-overdue-tasks-hourly": {
        "task":     "apps.tasks.tasks.check_overdue_tasks_task",
        "schedule": crontab(minute=0),  # every hour on the hour
    },
}
