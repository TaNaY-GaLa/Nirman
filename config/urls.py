"""
Nirman AI — Root URL Configuration
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth (JWT + register + profile)
    path("api/", include("apps.users.urls")),

    # Core inspection pipeline
    path("api/", include("apps.inspections.urls")),

    # Alerts
    path("api/", include("apps.alerts.urls")),

    # Tasks
    path("api/", include("apps.tasks.urls")),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
