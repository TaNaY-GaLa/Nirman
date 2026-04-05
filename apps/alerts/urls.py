from django.urls import path
from apps.alerts.views import AlertListView, AlertMarkReadView, AlertMarkAllReadView

urlpatterns = [
    path("alerts/",                 AlertListView.as_view(),        name="alerts-list"),
    path("alerts/<int:pk>/read/",   AlertMarkReadView.as_view(),    name="alerts-mark-read"),
    path("alerts/read-all/",        AlertMarkAllReadView.as_view(), name="alerts-read-all"),
]
