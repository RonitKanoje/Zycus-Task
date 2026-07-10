from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import io
import logging
from project_health_agent.backend.services.pipeline_service import run_project_pipeline, prepare_structured_data
from project_health_agent.backend.services.llm_service import generate_explanations

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze")
async def analyze_project(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Invalid file type. Only Excel (.xlsx, .xls) files are supported.")
    
    try:
        contents = await file.read()
        raw_df = pd.read_excel(io.BytesIO(contents))
        
        # 1. Run Pipeline
        final_df, summary_df = run_project_pipeline(raw_df)
        
        # 2. Extract structured data
        structured_data = prepare_structured_data(final_df, summary_df)
        
        # 3. Generate LLM explanations
        llm_response = generate_explanations(structured_data)
        
        # 4. Construct final response
        response_payload = {
            "project_summary": structured_data["project_summary"],
            "phase_summary": structured_data["phase_summary"],
            "critical_tasks": structured_data["critical_tasks"],
            "task_table": structured_data["task_table"],
            "charts": structured_data["charts"],
            "llm_summary": llm_response.model_dump()
        }
        
        return JSONResponse(content=response_payload)
        
    except Exception as e:
        logger.exception("Error processing project analysis.")
        raise HTTPException(status_code=500, detail=f"An error occurred while processing the file: {str(e)}")
