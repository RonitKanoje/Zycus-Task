from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import logging
from project_health_agent.backend.services.llm_service import generate_presentation_narratives
from project_health_agent.backend.services.presentation_service import generate_pptx_from_json
from typing import Dict, Any


router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/generate-presentation")
async def generate_presentation(data: Dict[str, Any]):

    try:
        if "project_summary" not in data:
            raise HTTPException(status_code=400, detail="Invalid data format. Missing project_summary.")
            
        # 1. Generate Narratives specifically for the presentation
        llm_narratives = generate_presentation_narratives(data)
        
        # 2. Build the PowerPoint file in memory
        ppt_stream = generate_pptx_from_json(data, llm_narratives.model_dump())
        
        # 3. Return as a StreamingResponse for download
        return StreamingResponse(
            ppt_stream,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            headers={
                "Content-Disposition": "attachment; filename=Executive_Presentation.pptx"
            }
        )
        
    except Exception as e:
        logger.exception("Error generating presentation.")
        raise HTTPException(status_code=500, detail=f"An error occurred while generating the PPTX: {str(e)}")
