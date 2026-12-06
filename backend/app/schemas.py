"""Pydantic schemas for the AgriSense-LLM API."""
from typing import List, Optional

from pydantic import BaseModel, Field


class FarmContext(BaseModel):
    crop: str = Field(..., examples=["rice"])
    state: str = Field(..., examples=["Uttarakhand"])
    soil_type: Optional[str] = Field(None, examples=["loamy"])
    growth_stage: Optional[str] = Field(None, examples=["vegetative"])
    weather: Optional[str] = Field(None, examples=["heavy rainfall"])
    irrigation: Optional[str] = Field(None, examples=["rainfed"])


class AdvisoryRequest(BaseModel):
    context: FarmContext
    question: str = Field(..., min_length=3)
    rag_enabled: Optional[bool] = Field(
        None,
        description="Per-request override for RAG (M1/M3 vs M2/M4 selection). "
                    "Omit to use the server default.",
    )
    language: str = Field(
        "en",
        description='Answer language for the advisory text: "en" (English) or '
                    '"hi" (Hindi, Devanagari). JSON keys and the confidence value '
                    'stay English either way.',
    )


class EvidenceItem(BaseModel):
    title: str
    source_family: str
    source_url: str
    excerpt: str
    score: float


class AdvisoryResponse(BaseModel):
    recommendation: str
    explanation: str
    evidence: List[EvidenceItem]
    confidence: str  # High / Moderate / Low
    next_action: str
    safety_note: str
    model_config_used: str  # M1 base / M2 fine-tuned / M3 base+RAG / M4 fine-tuned+RAG
    fallback_used: bool = False


class HealthResponse(BaseModel):
    status: str
    provider: str
    rag_enabled: bool
    finetuned_adapter: bool
