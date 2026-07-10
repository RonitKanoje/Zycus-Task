from pydantic import BaseModel, Field
from typing import List, Literal

class ExecutiveRecommendation(BaseModel):
    problem: str = Field(description="The problem identified.")
    impact: str = Field(description="The impact of the problem.")
    suggested_action: str = Field(description="The suggested action to address the problem.")
    expected_outcome: str = Field(description="The expected outcome if the action is taken.")
    priority: Literal["High", "Medium", "Low"] = Field(description="The priority of the recommendation.")

class PresentationResponse(BaseModel):
    executive_summary: str = Field(description="A concise, high-level summary of the project status.")
    cross_project_trends: List[str] = Field(description="Cross-project trends (e.g., common delay patterns or dependency bottlenecks).")
    executive_recommendations: List[ExecutiveRecommendation] = Field(description="Executive-level recommendations.")
