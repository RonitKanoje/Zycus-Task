from pydantic import BaseModel, Field
from typing import List

class PhaseSummary(BaseModel):
    phase_name: str = Field(description="The name of the phase.")
    current_health: str = Field(description="The current health status of the phase.")
    why_rag: str = Field(description="Explanation for why the phase has its current RAG status.")
    major_risks: str = Field(description="Major risks identified for this phase.")
    suggested_action: str = Field(description="Suggested action to mitigate risks or improve health.")

class CriticalTaskExplanation(BaseModel):
    task_name: str = Field(description="The name of the critical task.")
    why_red: str = Field(description="Explanation for why the task is marked as critical or delayed.")
    impact_on_project: str = Field(description="The impact this task's status has on the overall project.")
    recommended_mitigation: str = Field(description="Recommended mitigation steps.")

class AnalysisResponse(BaseModel):
    executive_summary: str = Field(description="A concise paragraph explaining the overall health, primary concerns, and delays based on the project_summary and critical_tasks.")
    project_health_explanation: str = Field(description="Explain why the project has its current RAG and score, which metrics contributed, and the biggest risks.")
    phase_summaries: List[PhaseSummary] = Field(description="Summaries of the individual project phases.")
    critical_task_explanations: List[CriticalTaskExplanation] = Field(description="Explanations for the critical tasks.")
    recommendations: List[str] = Field(description="A list of actionable recommendations.")
