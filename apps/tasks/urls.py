from django.urls import path
from apps.tasks.views import (
    TaskListView,
    TaskDetailView,
    TaskStatusUpdateView,
    CheckOverdueTasksView,
)

urlpatterns = [
    path("tasks/",                          TaskListView.as_view(),          name="tasks-list"),
    path("tasks/<int:pk>/",                 TaskDetailView.as_view(),        name="tasks-detail"),
    path("tasks/<int:pk>/status/",          TaskStatusUpdateView.as_view(),  name="tasks-status"),
    path("tasks/check-overdue/",            CheckOverdueTasksView.as_view(), name="tasks-check-overdue"),
]
