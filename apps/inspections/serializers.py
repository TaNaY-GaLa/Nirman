"""
Nirman AI — Inspection Serializers
Domain: Post-construction building & pipeline defects only.
"""

from rest_framework import serializers
from apps.inspections.models import Inspection


# -----------------------------------------------------------------------
# INPUT — POST /api/inspect/
# -----------------------------------------------------------------------

class InspectionCreateSerializer(serializers.Serializer):
    """Validates incoming inspection submission."""

    image    = serializers.ImageField(required=False)
    notes    = serializers.CharField(required=False, allow_blank=True, default="")
    source   = serializers.ChoiceField(
        choices=["gemini", "simulated"],
        default="gemini",
    )
    scenario = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="For simulated mode — scenario key from SIMULATED_DEFECT_SCENARIOS",
    )

    # Optional location
    latitude      = serializers.FloatField(required=False, allow_null=True)
    longitude     = serializers.FloatField(required=False, allow_null=True)
    location_name = serializers.CharField(required=False, allow_blank=True, default="")


# -----------------------------------------------------------------------
# OUTPUT — full inspection response
# -----------------------------------------------------------------------

class InspectionResponseSerializer(serializers.ModelSerializer):
    """
    Full response payload — returned after POST /api/inspect/
    and GET /api/inspection/<id>/.
    Matches the spec exactly.
    """

    class Meta:
        model  = Inspection
        fields = [
            "id",
            "image",
            "defect",
            "all_defects",
            "severity",
            "description",
            "confidence",
            "risk",
            "priority",
            "deadline",
            "status",
            "latitude",
            "longitude",
            "location_name",
            "notes",
            "source",
            "created_at",
        ]


# -----------------------------------------------------------------------
# LIST — lightweight, GET /api/inspections/
# -----------------------------------------------------------------------

class InspectionListSerializer(serializers.ModelSerializer):
    """Compact serializer for list views — avoids over-fetching."""

    class Meta:
        model  = Inspection
        fields = [
            "id",
            "defect",
            "severity",
            "risk",
            "priority",
            "deadline",
            "status",
            "location_name",
            "created_at",
        ]

