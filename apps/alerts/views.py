"""
Alert Views — Person 1
API for alert retrieval and marking as read
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.alerts.models import Alert
from apps.alerts.serializers import AlertSerializer
from apps.alerts.services import mark_alert_read, get_unread_alerts


class AlertListView(APIView):
    """
    GET /api/alerts/
    Returns all alerts. Filter by:
    ?unread=true  — only unread
    ?type=CRITICAL_INSPECTION
    """

    def get(self, request):
        queryset = Alert.objects.select_related("inspection").all()

        unread = request.query_params.get("unread")
        alert_type = request.query_params.get("type")

        if unread == "true":
            queryset = queryset.filter(is_read=False)
        if alert_type:
            queryset = queryset.filter(alert_type=alert_type.upper())

        serializer = AlertSerializer(queryset, many=True)
        return Response({
            "count":        queryset.count(),
            "unread_count": Alert.objects.filter(is_read=False).count(),
            "alerts":       serializer.data,
        })


class AlertMarkReadView(APIView):
    """
    PATCH /api/alerts/<id>/read/
    Mark a single alert as acknowledged
    """

    def patch(self, request, pk):
        try:
            alert = mark_alert_read(pk)
        except Alert.DoesNotExist:
            return Response({"error": "Alert not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response({
            "success": True,
            "alert":   AlertSerializer(alert).data,
        })


class AlertMarkAllReadView(APIView):
    """
    PATCH /api/alerts/read-all/
    Mark all unread alerts as read (bulk acknowledge)
    """

    def patch(self, request):
        updated = Alert.objects.filter(is_read=False).update(is_read=True)
        return Response({
            "success":       True,
            "alerts_marked": updated,
            "message":       f"{updated} alerts marked as read",
        })
