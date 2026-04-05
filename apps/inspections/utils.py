"""
Nirman AI — Risk Engine (utils.py)
===================================
Domain: Post-construction building & pipeline defect detection.

Business logic:
    calculate_risk(severity)  → 30 / 60 / 90
    get_priority(risk)        → Low / Moderate / Critical
    get_deadline(priority)    → 7 days / 3 days / 24 hrs

Also exposes:
    calculate_risk_score(severity, defects) → full dict for views
    get_simulated_ai_output(scenario_key)   → test data
"""

import logging
import random

logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------
# DOMAIN-LOCKED DEFECT WEIGHTS
# Only building & pipeline defects relevant to Nirman AI
# -----------------------------------------------------------------------
DEFECT_WEIGHTS = {
    # Building defects
    "crack":        30,
    "leakage":      35,
    "dampness":     20,
    "paint_damage": 10,
    # Pipeline defects
    "pipe_leakage":  35,
    "corrosion":     30,
    "joint_failure": 40,
    # Fallback
    "unknown":       10,
}
DEFAULT_DEFECT_WEIGHT = 10


# -----------------------------------------------------------------------
# CORE BUSINESS LOGIC FUNCTIONS
# -----------------------------------------------------------------------

def calculate_risk(severity: str) -> int:
    """
    Map AI severity string to a risk score.
        High   → 90
        Medium → 60
        Low    → 30  (default fallback)
    """
    mapping = {
        "high":   90,
        "medium": 60,
        "low":    30,
    }
    return mapping.get(severity.strip().lower(), 30)


def get_priority(risk: int) -> str:
    """
    Convert risk score to priority tier.
        ≥ 80 → Critical
        ≥ 50 → Moderate
        else → Low
    """
    if risk >= 80:
        return "Critical"
    if risk >= 50:
        return "Moderate"
    return "Low"


def get_deadline(priority: str) -> str:
    """
    Return human-readable repair deadline.
        Critical → 24 hrs
        Moderate → 3 days
        Low      → 7 days
    """
    mapping = {
        "Critical": "24 hrs",
        "Moderate": "3 days",
        "Low":      "7 days",
    }
    return mapping.get(priority, "7 days")


# -----------------------------------------------------------------------
# COMPOSITE HELPER — called from views.py
# -----------------------------------------------------------------------

def calculate_risk_score(severity: str, defects: list) -> dict:
    """
    Full risk pipeline used by views.
    Accepts Gemini output (severity + defect list) and returns
    a complete dict ready to save onto the Inspection model.

    Returns:
        {
            "risk_score": int,
            "priority":   str,
            "deadline":   str,
            "score_breakdown": {...}
        }
    """
    severity_clean = severity.strip().title() if severity else "Low"

    # Normalise AI severity variants to Low/Medium/High
    severity_map = {
        # exact matches
        "Low": "Low", "Medium": "Medium", "High": "High",
        # common AI variants
        "Minor":    "Low",
        "None":     "Low",
        "Moderate": "Medium",
        "Severe":   "High",
        "Critical": "High",
        "none":     "Low",
        "minor":    "Low",
        "moderate": "Medium",
        "severe":   "High",
        "critical": "High",
        "low":      "Low",
        "medium":   "Medium",
        "high":     "High",
    }
    normalised_severity = severity_map.get(severity_clean, "Low")

    risk     = calculate_risk(normalised_severity)
    priority = get_priority(risk)
    deadline = get_deadline(priority)

    logger.debug(
        f"[RiskEngine] severity={normalised_severity} → risk={risk}, "
        f"priority={priority}, deadline={deadline}"
    )

    return {
        "risk_score": risk,
        "priority":   priority,
        "deadline":   deadline,
        # Legacy key expected by old views / tasks
        "deadline_date": None,
        "assigned_to":   _assign_role(priority),
        "score_breakdown": {
            "severity_input":       severity,
            "severity_normalised":  normalised_severity,
            "risk_score":           risk,
            "priority":             priority,
            "deadline":             deadline,
        },
    }


def _assign_role(priority: str) -> str:
    """Map priority → responsible role."""
    return {
        "Critical": "senior_engineer",
        "Moderate": "engineer",
        "Low":      "inspector",
    }.get(priority, "inspector")


# -----------------------------------------------------------------------
# SIMULATED TEST DATA — domain-locked to Nirman AI
# -----------------------------------------------------------------------

SIMULATED_DEFECT_SCENARIOS = {
    "building_crack_high": {
        "defects":     ["crack", "dampness"],
        "severity":    "High",
        "description": "Severe structural crack with surrounding dampness detected on load-bearing wall.",
        "confidence":  0.93,
    },
    "pipeline_corrosion": {
        "defects":     ["corrosion", "pipe_leakage"],
        "severity":    "High",
        "description": "Active corrosion and leakage at pipeline joint — immediate intervention required.",
        "confidence":  0.90,
    },
    "paint_leakage_medium": {
        "defects":     ["paint_damage", "leakage"],
        "severity":    "Medium",
        "description": "Water leakage causing paint damage on exterior facade.",
        "confidence":  0.85,
    },
    "joint_failure_medium": {
        "defects":     ["joint_failure"],
        "severity":    "Medium",
        "description": "Pipeline joint failure detected — risk of progressive leakage.",
        "confidence":  0.87,
    },
    "minor_dampness": {
        "defects":     ["dampness"],
        "severity":    "Low",
        "description": "Surface dampness on interior wall — monitor for progression.",
        "confidence":  0.80,
    },
    "minor_paint_damage": {
        "defects":     ["paint_damage"],
        "severity":    "Low",
        "description": "Cosmetic paint peeling with no structural concern detected.",
        "confidence":  0.78,
    },
}


def get_simulated_ai_output(scenario_key: str = None) -> dict:
    """Return a simulated Gemini-style AI response for testing."""
    if scenario_key and scenario_key in SIMULATED_DEFECT_SCENARIOS:
        return SIMULATED_DEFECT_SCENARIOS[scenario_key]
    key = random.choice(list(SIMULATED_DEFECT_SCENARIOS.keys()))
    return {**SIMULATED_DEFECT_SCENARIOS[key], "scenario_key": key}

