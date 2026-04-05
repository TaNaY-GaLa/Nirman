"""
Task Views — Person 1
CRUD + status update for workflow tasks
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.tasks.models import Task
from apps.tasks.serializers import TaskSerializer, TaskStatusUpdateSerializer
from apps.tasks.services import update_task_status, get_overdue_tasks
from apps.alerts.services import create_overdue_alert


class TaskListView(APIView):
    """
    GET /api/tasks/
    Returns all tasks. Supports filters:
    ?status=PENDING
    ?priority=CRITICAL
    ?assigned_to=senior_engineer
    """

    def get(self, request):
        queryset = Task.objects.select_related("inspection").all()

        # Filters
        priority    = request.query_params.get("priority")
        task_status = request.query_params.get("status")
        assigned_to = request.query_params.get("assigned_to")

        if priority:
            queryset = queryset.filter(priority=priority.upper())
        if task_status:
            queryset = queryset.filter(status=task_status.upper())
        if assigned_to:
            queryset = queryset.filter(assigned_to=assigned_to)

        serializer = TaskSerializer(queryset, many=True)
        return Response({
            "count": queryset.count(),
            "tasks": serializer.data,
        })


class TaskDetailView(APIView):
    """
    GET  /api/tasks/<id>/  — detail
    PATCH /api/tasks/<id>/status/ — update status
    """

    def get(self, request, pk):
        try:
            task = Task.objects.select_related("inspection").get(pk=pk)
        except Task.DoesNotExist:
            return Response({"error": "Task not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response(TaskSerializer(task).data)


class TaskStatusUpdateView(APIView):
    """
    PATCH /api/tasks/<id>/status/
    Body: { "status": "IN_PROGRESS" | "RESOLVED" | "OVERDUE" }
    """

    def patch(self, request, pk):
        serializer = TaskStatusUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            task = update_task_status(pk, serializer.validated_data["status"])
        except Task.DoesNotExist:
            return Response({"error": "Task not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response({
            "success": True,
            "task": TaskSerializer(task).data,
        })


class CheckOverdueTasksView(APIView):
    """
    POST /api/tasks/check-overdue/
    Manually trigger overdue check + generate alerts.
    In production, this would be a scheduled cron job.
    For hackathon — call it from a button in dashboard.
    """

    def post(self, request):
        overdue = get_overdue_tasks()
        alerts_created = 0

        for task in overdue:
            # Only create alert if not already flagged
            if task.status != Task.Status.OVERDUE:
                task.status = Task.Status.OVERDUE
                task.save()
                create_overdue_alert(task)
                alerts_created += 1

        return Response({
            "success":        True,
            "overdue_count":  overdue.count(),
            "alerts_created": alerts_created,
            "message":        f"{alerts_created} overdue alerts generated",
        })
