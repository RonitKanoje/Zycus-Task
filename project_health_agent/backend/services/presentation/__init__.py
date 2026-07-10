"""
presentation package
====================
Modular PowerPoint generation package.

Public API (re-exported for backward-compatibility with existing imports):
    from project_health_agent.backend.services.presentation import generate_pptx_from_json
"""
from .presentation_service import generate_pptx_from_json

__all__ = ["generate_pptx_from_json"]
