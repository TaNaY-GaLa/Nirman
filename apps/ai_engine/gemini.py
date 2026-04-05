"""
Gemini Integration — Person 1 + Person 2 (YOU)
Sends image to Gemini API → returns structured defect JSON
"""

import json
import io
import os
from django.conf import settings


def analyze_image(image_path: str) -> dict:
    """
    Send image to Gemini Vision API.
    Returns structured defect data for the risk engine.

    Args:
        image_path: absolute path to the uploaded image file

    Returns:
        {
            "defects": ["crack", "rust"],
            "severity": "severe",
            "description": "Large structural crack detected...",
            "confidence": 0.92
        }
    """
    api_key = settings.GEMINI_API_KEY

    if not api_key:
        print("[Gemini] No API key found — using mock response")
        return _mock_gemini_response()

    try:
        import google.generativeai as genai
        from PIL import Image
        from apps.ai_engine.prompts import GEMINI_INSPECTION_PROMPT

        # Configure Gemini
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")

        # Load image
        image = Image.open(image_path)

        # Call Gemini Vision
        response = model.generate_content([GEMINI_INSPECTION_PROMPT, image])

        # Clean response text (remove markdown fences if any)
        raw_text = response.text.strip()
        raw_text = raw_text.replace("```json", "").replace("```", "").strip()

        # Parse JSON
        result = json.loads(raw_text)

        return {
            "defects":     result.get("defects", []),
            "severity":    result.get("severity", "none").lower(),
            "description": result.get("description", ""),
            "confidence":  float(result.get("confidence", 0.0)),
        }

    except json.JSONDecodeError as e:
        print(f"[Gemini] JSON parse error: {e}")
        print(f"[Gemini] Raw response: {response.text if 'response' in dir() else 'N/A'}")
        return _mock_gemini_response()

    except Exception as e:
        print(f"[Gemini] Error: {e}")
        return _mock_gemini_response()


def _mock_gemini_response() -> dict:
    """Fallback when Gemini fails — for development/testing."""
    return {
        "defects":     ["crack"],
        "severity":    "moderate",
        "description": "Mock response — Gemini API unavailable.",
        "confidence":  0.5,
    }
