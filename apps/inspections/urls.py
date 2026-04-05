"""
Nirman AI — Inspection URL Routes
"""

from django.urls import path
from apps.inspections.views import (
    ProcessInspectionView,
    InspectionListView,
    InspectionDetailView,
    ResolveInspectionView,
    DashboardStatsView,
)

urlpatterns = [
    # Main pipeline — submit inspection image
    path("inspect/",                          ProcessInspectionView.as_view(),  name="inspect"),

    # List all inspections (with filters)
    path("inspections/",                      InspectionListView.as_view(),     name="inspections-list"),

    # Single inspection detail
    path("inspection/<int:pk>/",              InspectionDetailView.as_view(),   name="inspection-detail"),

    # Mark inspection as resolved
    path("inspection/<int:pk>/resolve/",      ResolveInspectionView.as_view(),  name="inspection-resolve"),

    # Dashboard summary
    path("dashboard/stats/",                  DashboardStatsView.as_view(),     name="dashboard-stats"),
]
