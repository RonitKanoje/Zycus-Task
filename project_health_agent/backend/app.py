from fastapi import FastAPI
from project_health_agent.backend.routes.analyze import router as analyze_router
from project_health_agent.backend.routes.presentation import router as presentation_router
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

app = FastAPI(
    title="Project Health Reporting AI API",
    description="API for evaluating project health and generating AI explanations.",
    version="1.0.0"
)

# Include routers
app.include_router(analyze_router)
app.include_router(presentation_router)

@app.get("/health")

def health_check():
    return {"status": "healthy"}
