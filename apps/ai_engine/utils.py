"""
AI Engine utilities — helper for Person 1 to call Gemini safely
"""

from apps.ai_engine.gemini import analyze_image


def get_ai_analysis(image_path: str) -> dict:
    """
    Wrapper around Gemini call.
    Person 1 calls this from views when source='gemini'
    and an actual image file is provided.
    """
    return analyze_image(image_path)
