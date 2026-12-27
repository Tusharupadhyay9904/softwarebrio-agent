from typing import List, Optional
from pydantic import BaseModel, Field

class TeamMember(BaseModel):
    name: str
    role: str
    linkedin_url: Optional[str] = None

class CompanyIntel(BaseModel):
    domain: str
    company_overview: str = Field(description="Concise 2-sentence summary of what they do.")
    target_audience: str = Field(description="ICP / who the product is built for.")
    contact_points: List[str] = Field(default_factory=list, description="Public emails like contact@, sales@, support@.")
    leadership: List[TeamMember] = Field(default_factory=list)
    confidence_score: float = Field(ge=0.0, le=1.0, description="Quality/completeness score between 0.0 and 1.0.")
    status: str = Field(default="success")
