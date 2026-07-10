import json
from typing import Dict, Any
from google import genai
from google.genai import types
from pydantic import ValidationError
from project_health_agent.backend.utils.config import settings
from project_health_agent.backend.services.prompts import ANALYSIS_PROMPT, PRESENTATION_PROMPT
from project_health_agent.backend.schemas.analysis import AnalysisResponse
from project_health_agent.backend.schemas.presentation import PresentationResponse
import logging

logger = logging.getLogger(__name__)

try:
    client = genai.Client()
except Exception as e:
    logger.error(f"Failed to initialize Gemini Client: {e}")
    client = None

def generate_explanations(structured_data: Dict[str, Any]) -> AnalysisResponse:

    if not client:
        raise RuntimeError("LLM client not initialized. Check GEMINI_API_KEY.")

    llm_payload = {
        "project_summary": structured_data["project_summary"],
        "phase_summary": structured_data["phase_summary"],
        # Only take top 10 critical tasks to save tokens
        "critical_tasks": structured_data["critical_tasks"][:10] 
    }

    prompt = ANALYSIS_PROMPT.format(
        payload=json.dumps(llm_payload, indent=2)
    )

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=AnalysisResponse,
                temperature=0.2,
            ),
        )
        
        if not response.parsed:
            raise ValueError("No parsed response returned from Gemini.")
            
        return response.parsed

    except ValidationError as e:
        logger.error(f"Validation error in LLM response: {e}")
        raise ValueError(f"LLM generated invalid structure: {str(e)}")
    except Exception as e:
        logger.error(f"Error generating LLM content: {e}")
        raise RuntimeError(f"Failed to generate LLM explanations: {str(e)}")


def generate_presentation_narratives(structured_data: Dict[str, Any]) -> PresentationResponse:

    if not client:
        raise RuntimeError("LLM client not initialized.")
        
    llm_payload = {
        "project_summary": structured_data.get("project_summary", {}),
        "phase_summary": structured_data.get("phase_summary", []),
        "critical_tasks": structured_data.get("critical_tasks", [])[:20]
    }
    
    prompt = PRESENTATION_PROMPT.format(
        payload=json.dumps(llm_payload, indent=2)
    )
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=PresentationResponse,
                temperature=0.3,
            ),
        )
        
        if not response.parsed:
            raise ValueError("No parsed response returned from Gemini.")
            
        return response.parsed
    except ValidationError as e:
        logger.error(f"Validation error in LLM PPT response: {e}")
        raise ValueError(f"LLM generated invalid structure for PPT: {str(e)}")
    except Exception as e:
        logger.error(f"Error generating PPT LLM content: {e}")
        raise RuntimeError(f"Failed to generate PPT narratives: {str(e)}")
