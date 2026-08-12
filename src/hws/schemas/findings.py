from pydantic import BaseModel, Field


class Span(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)

class PatternFinding(BaseModel):
    pattern_id: str
    severity: str
    span: Span
    evidence: str
    rationale: str
    recommended_action: str
    confidence: float = Field(ge=0.0, le=1.0)
