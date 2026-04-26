from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class PlanAndQueries(BaseModel):
    plan: str = Field(description="A concise research plan with 3-5 steps.")
    queries: list[str] = Field(description="Targeted web search queries.")


class EvidenceItem(BaseModel):
    source_id: str
    stance: Literal["supports", "contradicts"]
    quote: str = Field(description="Short quote or paraphrase from the source.")
    why_relevant: str


class ClaimFinding(BaseModel):
    id: str = Field(description="Short ID such as C1, C2, C3.")
    claim: str = Field(description="A decision-relevant claim.")
    evidence: list[EvidenceItem] = Field(description="Evidence linked to this claim.")
    confidence: float = Field(ge=0, le=1)
    status: Literal["strong", "uncertain", "weak"]


class ResearchAnalysis(BaseModel):
    claims: list[ClaimFinding]
    overall_confidence: float = Field(ge=0, le=1)
    missing_evidence: list[str] = Field(description="What the agent still needs to know.")
    should_continue_research: bool


class FinalMemo(BaseModel):
    memo: str = Field(description="Concise Markdown decision memo with source citations.")
