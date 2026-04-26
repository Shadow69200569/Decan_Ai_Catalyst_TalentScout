"""Pydantic schemas for all data structures."""

from pydantic import BaseModel, Field
from typing import Optional


# ── JD Parsing ──────────────────────────────────────────────

class JDInput(BaseModel):
    raw_text: str = Field(..., min_length=10, description="Raw job description text")


class ParsedJD(BaseModel):
    role: str
    must_have_skills: list[str]
    nice_to_have_skills: list[str]
    experience_required: str
    location: str
    tech_stack: list[str]
    soft_skills: list[str]
    key_responsibilities: list[str] = []


# ── Candidates ──────────────────────────────────────────────

class Candidate(BaseModel):
    name: str
    current_role: str
    experience_years: float
    skills: list[str]
    location: str
    recent_activity: str
    open_to_work: bool


# ── Matching ────────────────────────────────────────────────

class ScoreBreakdown(BaseModel):
    skill_overlap: float = Field(..., ge=0, le=100)
    experience_match: float = Field(..., ge=0, le=100)
    tech_stack_alignment: float = Field(..., ge=0, le=100)
    location_fit: float = Field(..., ge=0, le=100)
    role_similarity: float = Field(..., ge=0, le=100)


class MatchResult(BaseModel):
    candidate_name: str
    match_score: float = Field(..., ge=0, le=100)
    reason: str
    breakdown: ScoreBreakdown


# ── Conversation ────────────────────────────────────────────

class ConversationTurn(BaseModel):
    speaker: str  # "Recruiter" or candidate name
    message: str


class ConversationResult(BaseModel):
    candidate_name: str
    turns: list[ConversationTurn]
    candidate_intent: str  # "active", "passive", "not_interested"


# ── Interest ────────────────────────────────────────────────

class InterestResult(BaseModel):
    candidate_name: str
    interest_score: float = Field(..., ge=0, le=100)
    reason: str


# ── Ranked Output ───────────────────────────────────────────

class RankedCandidate(BaseModel):
    name: str
    match_score: float
    interest_score: float
    combined_score: float
    summary: str
    conversation_snippet: str


# ── API Response Wrappers ───────────────────────────────────

class PipelineResponse(BaseModel):
    parsed_jd: ParsedJD
    candidates: list[Candidate]
    match_results: list[MatchResult]
    conversations: list[ConversationResult]
    interest_results: list[InterestResult]
    ranked_shortlist: list[RankedCandidate]
    mode: str = "demo"
