"""
Nirman AI — Inspection Model
Domain: Post-construction infrastructure defect detection only.
Covers: Building defects (cracks, leakage, dampness, paint damage)
        + Pipeline defects (leakage, corrosion, joint failure).
"""

from django.db import models


class Inspection(models.Model):

    class Severity(models.TextChoices):
        LOW    = "Low",    "Low"
        MEDIUM = "Medium", "Medium"
        HIGH   = "High",   "High"

    class Priority(models.TextChoices):
        LOW      = "Low",      "Low"
        MODERATE = "Moderate", "Moderate"
        CRITICAL = "Critical", "Critical"

    class Status(models.TextChoices):
        PENDING  = "Pending",  "Pending"
        RESOLVED = "Resolved", "Resolved"

    # ----------------------------------------------------------------
    # Images
    # ----------------------------------------------------------------
    image = models.ImageField(
        upload_to="nirman/inspections/%Y/%m/%d/",
        null=True,
        blank=True,
        help_text="Primary inspection photo",
    )
    before_image = models.ImageField(
        upload_to="nirman/before/%Y/%m/%d/",
        null=True,
        blank=True,
        help_text="Pre-repair photograph",
    )
    after_image = models.ImageField(
        upload_to="nirman/after/%Y/%m/%d/",
        null=True,
        blank=True,
        help_text="Post-repair photograph",
    )

    # ----------------------------------------------------------------
    # AI Output — domain-scoped to Nirman AI
    # ----------------------------------------------------------------
    defect = models.CharField(
        max_length=100,
        default="Unknown",
        help_text="Primary defect: Crack / Leakage / Dampness / Paint Damage / "
                  "Pipe Leakage / Corrosion / Joint Failure",
    )
    all_defects = models.JSONField(
        default=list,
        help_text="Full defect list returned by AI",
    )
    severity = models.CharField(
        max_length=10,
        choices=Severity.choices,
        default=Severity.LOW,
    )
    description = models.TextField(
        blank=True,
        help_text="AI-generated description of the defect",
    )
    confidence = models.FloatField(
        default=0.0,
        help_text="AI confidence score 0.0–1.0",
    )

    # ----------------------------------------------------------------
    # Risk Engine Output
    # ----------------------------------------------------------------
    risk = models.IntegerField(
        default=0,
        help_text="Risk score: High=90 / Medium=60 / Low=30",
    )
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.LOW,
    )
    deadline = models.CharField(
        max_length=20,
        default="7 days",
        help_text="24 hrs / 3 days / 7 days",
    )

    # ----------------------------------------------------------------
    # Lifecycle
    # ----------------------------------------------------------------
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    # ----------------------------------------------------------------
    # Location (optional)
    # ----------------------------------------------------------------
    latitude      = models.FloatField(null=True, blank=True)
    longitude     = models.FloatField(null=True, blank=True)
    location_name = models.CharField(max_length=255, blank=True)

    # ----------------------------------------------------------------
    # Meta
    # ----------------------------------------------------------------
    notes      = models.TextField(blank=True)
    source     = models.CharField(max_length=20, default="gemini")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering            = ["-created_at"]
        verbose_name        = "Inspection"
        verbose_name_plural = "Inspections"

    def __str__(self):
        return f"Inspection #{self.pk} | {self.defect} | {self.priority} | {self.status}"

    @property
    def is_critical(self):
        return self.priority == self.Priority.CRITICAL

    @property
    def has_location(self):
        return self.latitude is not None and self.longitude is not None
