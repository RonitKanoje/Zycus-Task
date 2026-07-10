# from fastapi import FastAPI, UploadFile, File
# import pandas as pd
# import io
# from project_health_agent.backend.pipeline.pipeline import run_pipeline

# app = FastAPI(title="Project Health Reporting Agent")

# @app.post("/analyze")
# async def analyze_project(file: UploadFile = File(...)):
#     contents = await file.read()
    
#     try:
#         # Detect file type and read
#         if file.filename.endswith('.csv'):
#             raw_df = pd.read_csv(io.BytesIO(contents))
#         elif file.filename.endswith('.xlsx') or file.filename.endswith('.xls'):
#             raw_df = pd.read_excel(io.BytesIO(contents))
#         else:
#             return {"error": "Unsupported file format. Please upload a CSV or Excel file."}
            
#         final_df, summary_df = run_pipeline(raw_df)
        
#         return {
#             "summary": summary_df.to_dict(orient="records"),
#             "status": "success"
#         }
        
#     except Exception as e:
#         return {"error": str(e), "status": "failed"}

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)
