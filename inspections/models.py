from django.db import models
from django.contrib.auth.models import User


class Site(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Inspection(models.Model):
    STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('reviewed', 'Reviewed'),
        ('closed', 'Closed'),
    ]

    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='inspections')
    inspector = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='inspections')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_inspections')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    notes = models.TextField(blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.site.name} - {self.inspector} - {self.status}"

    @property
    def is_overdue(self):
        from django.utils import timezone
        if self.due_date and self.status not in ['reviewed', 'closed']:
            return self.due_date < timezone.now().date()
        return False


class InspectionImage(models.Model):
    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='inspections/')
    image_url = models.URLField(blank=True)  # Supabase storage URL

    # Gemini raw output
    gemini_defects = models.JSONField(default=list)
    gemini_severity = models.CharField(max_length=50, blank=True)
    gemini_description = models.TextField(blank=True)
    gemini_confidence = models.FloatField(default=0.0)

    # Your custom engine output
    risk_score = models.IntegerField(default=0)
    priority = models.CharField(max_length=20, blank=True)
    deadline_days = models.IntegerField(default=30)

    captured_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.inspection} - Risk: {self.risk_score}"


class Alert(models.Model):
    ALERT_TYPES = [
        ('high_risk', 'High Risk Detected'),
        ('overdue', 'Inspection Overdue'),
        ('critical', 'Critical Priority'),
    ]

    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.alert_type} - {self.inspection}"


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('inspector', 'Field Inspector'),
        ('manager', 'Manager'),
        ('admin', 'Admin'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='inspector')

    def __str__(self):
        return f"{self.user.username} - {self.role}"