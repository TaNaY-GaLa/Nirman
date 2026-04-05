from rest_framework import serializers
from apps.alerts.models import Alert


class AlertSerializer(serializers.ModelSerializer):
    inspection_id = serializers.IntegerField(source="inspection.pk", read_only=True)
    risk_score    = serializers.IntegerField(source="inspection.risk", read_only=True)

    class Meta:
        model  = Alert
        fields = [
            "id",
            "inspection_id",
            "risk_score",
            "alert_type",
            "level",
            "message",
            "is_read",
            "created_at",
        ]

