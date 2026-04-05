from rest_framework import serializers
from apps.tasks.models import Task


class TaskSerializer(serializers.ModelSerializer):
    inspection_id = serializers.IntegerField(source="inspection.pk",   read_only=True)
    risk_score    = serializers.IntegerField(source="inspection.risk",  read_only=True)
    is_overdue    = serializers.BooleanField(read_only=True)

    class Meta:
        model  = Task
        fields = [
            "id",
            "inspection_id",
            "risk_score",
            "assigned_to",
            "priority",
            "status",
            "deadline",
            "notes",
            "is_overdue",
            "created_at",
            "updated_at",
        ]


class TaskStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=["PENDING", "IN_PROGRESS", "RESOLVED", "OVERDUE"]
    )
