"""
Nirman AI — Inspection Views
Domain: Post-construction building & pipeline defect detection.

Endpoints:
    POST  /api/inspect/           — submit image → AI → risk → save
    GET   /api/inspections/       — list all inspections
    GET   /api/inspection/<id>/   — single inspection detail
    PATCH /api/inspection/<id>/resolve/ — mark resolved
    GET   /api/dashboard/stats/   — summary counts for dashboard
"""

import logging
import os

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.conf import settings
from rest_framework.permissions import AllowAny

from apps.inspections.models import Inspection
from apps.inspections.serializers import (
    InspectionCreateSerializer,
    InspectionResponseSerializer,
    InspectionListSerializer,
)
from apps.inspections.utils import calculate_risk_score, get_simulated_ai_output
from apps.ai_engine.gemini import analyze_image

logger = logging.getLogger(__name__)


# =====================================================
# PROCESS INSPECTION (MAIN PIPELINE)
# =====================================================
class ProcessInspectionView(APIView):
    """
    POST /api/inspect/

    Flow:
        1. Accept multipart image upload
        2. Call Gemini AI → extract defects + severity
        3. Run risk engine → risk / priority / deadline
        4. Save Inspection record
        5. Signal auto-creates Alert if priority = Critical
        6. Return structured response
    """
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    permission_classes = [AllowAny]
    def post(self, request):
        logger.info("[ProcessInspection] New submission received.")

        data = request.data.copy()
        image_file = request.FILES.get("image")

        if image_file:
            data["image"] = image_file
            logger.info(f"[ProcessInspection] Image received: {image_file.name}")
        else:
            logger.warning("[ProcessInspection] No image in request.")

        serializer = InspectionCreateSerializer(data=data)
        if not serializer.is_valid():
            logger.error(f"[ProcessInspection] Validation failed: {serializer.errors}")
            return Response(
                {"success": False, "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated = serializer.validated_data
        ai_output = None

        # ----------------------------------------------------------------
        # MODE 1: Real image → Gemini AI
        # ----------------------------------------------------------------
        if image_file:
            temp_path = os.path.join(settings.MEDIA_ROOT, "temp_" + image_file.name)
            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

            try:
                with open(temp_path, "wb+") as f:
                    for chunk in image_file.chunks():
                        f.write(chunk)

                ai_output = analyze_image(temp_path)
                logger.info(f"[ProcessInspection] Gemini response: {ai_output}")

            except Exception as exc:
                logger.error(
                    f"[ProcessInspection] Gemini failed: {exc} — applying fallback."
                )
                ai_output = {
                    "defects":     ["unknown"],
                    "severity":    "Low",
                    "description": "AI analysis failed. Manual review required.",
                    "confidence":  0.0,
                }
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        # ----------------------------------------------------------------
        # MODE 2: Simulated test data (no image required)
        # ----------------------------------------------------------------
        elif validated.get("source") == "simulated":
            ai_output = get_simulated_ai_output(validated.get("scenario"))
            logger.info(f"[ProcessInspection] Simulated output: {ai_output}")

        # ----------------------------------------------------------------
        # Fallback when neither image nor simulated
        # ----------------------------------------------------------------
        if ai_output is None:
            ai_output = {
                "defects":     ["unknown"],
                "severity":    "Low",
                "description": "No image provided and source is not simulated.",
                "confidence":  0.0,
            }

        # ----------------------------------------------------------------
        # RISK ENGINE
        # ----------------------------------------------------------------
        defects_list = ai_output.get("defects", [])
        severity     = ai_output.get("severity", "Low")

        risk_output = calculate_risk_score(severity=severity, defects=defects_list)

        logger.info(
            f"[ProcessInspection] Risk: score={risk_output['risk_score']}, "
            f"priority={risk_output['priority']}"
        )

        # ----------------------------------------------------------------
        # SAVE  —  signal fires → Alert created if Critical
        # ----------------------------------------------------------------
        inspection = Inspection.objects.create(
            image=image_file,
            defect=(
                defects_list[0].replace("_", " ").title()
                if defects_list else "Unknown"
            ),
            all_defects=defects_list,
            severity=severity,
            description=ai_output.get("description", ""),
            confidence=float(ai_output.get("confidence", 0.0)),
            risk=risk_output["risk_score"],
            priority=risk_output["priority"],
            deadline=risk_output["deadline"],
            status=Inspection.Status.PENDING,
            latitude=validated.get("latitude"),
            longitude=validated.get("longitude"),
            location_name=validated.get("location_name", ""),
            notes=validated.get("notes", ""),
            source=validated.get("source", "gemini"),
        )

        logger.info(f"[ProcessInspection] Saved Inspection #{inspection.pk}.")

        return Response(
            {
                "success": True,
                "message": f"Inspection processed — Priority: {inspection.priority}",
                "inspection": InspectionResponseSerializer(inspection).data,
                "ai_output": ai_output,
                "risk_engine_output": risk_output["score_breakdown"],
            },
            status=status.HTTP_201_CREATED,
        )


# =====================================================
# LIST INSPECTIONS
# =====================================================
class InspectionListView(APIView):
    """
    GET /api/inspections/
    Filters: ?priority=Critical  ?severity=High  ?status=Pending  ?source=gemini
    """

    def get(self, request):
        queryset = Inspection.objects.all()

        priority = request.query_params.get("priority")
        severity = request.query_params.get("severity")
        status_f = request.query_params.get("status")
        source   = request.query_params.get("source")

        if priority:
            queryset = queryset.filter(priority=priority)
        if severity:
            queryset = queryset.filter(severity=severity)
        if status_f:
            queryset = queryset.filter(status=status_f)
        if source:
            queryset = queryset.filter(source=source)

        serializer = InspectionListSerializer(queryset, many=True)
        return Response({
            "count":       queryset.count(),
            "inspections": serializer.data,
        })


# =====================================================
# INSPECTION DETAIL
# =====================================================
class InspectionDetailView(APIView):
    """GET /api/inspection/<id>/"""

    def get(self, request, pk):
        try:
            inspection = Inspection.objects.get(pk=pk)
        except Inspection.DoesNotExist:
            return Response(
                {"error": f"Inspection {pk} not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(InspectionResponseSerializer(inspection).data)


# =====================================================
# RESOLVE INSPECTION
# =====================================================
class ResolveInspectionView(APIView):
    """PATCH /api/inspection/<id>/resolve/"""

    def patch(self, request, pk):
        try:
            inspection = Inspection.objects.get(pk=pk)
        except Inspection.DoesNotExist:
            return Response(
                {"error": f"Inspection {pk} not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if inspection.status == Inspection.Status.RESOLVED:
            return Response(
                {"message": "Inspection is already resolved."},
                status=status.HTTP_200_OK,
            )

        inspection.status = Inspection.Status.RESOLVED
        inspection.save(update_fields=["status", "updated_at"])
        logger.info(f"[ResolveInspection] Inspection #{pk} marked Resolved.")

        return Response({
            "success":     True,
            "message":     f"Inspection #{pk} resolved.",
            "inspection":  InspectionResponseSerializer(inspection).data,
        })


# =====================================================
# DASHBOARD STATS
# =====================================================
class DashboardStatsView(APIView):
    """GET /api/dashboard/stats/"""

    def get(self, request):
        from apps.alerts.models import Alert
        from django.db.models import Avg

        total          = Inspection.objects.count()
        critical_count = Inspection.objects.filter(priority="Critical").count()
        high_risk      = Inspection.objects.filter(risk__gte=80).count()
        resolved_count = Inspection.objects.filter(status="Resolved").count()
        pending_count  = Inspection.objects.filter(status="Pending").count()
        unread_alerts  = Alert.objects.filter(is_read=False).count()
        avg_risk       = Inspection.objects.aggregate(avg=Avg("risk"))["avg"]

        return Response({
            "total_inspections": total,
            "critical_count":    critical_count,
            "high_risk_count":   high_risk,
            "resolved_count":    resolved_count,
            "pending_count":     pending_count,
            "unread_alerts":     unread_alerts,
            "avg_risk_score":    round(avg_risk, 1) if avg_risk else 0,
        })
