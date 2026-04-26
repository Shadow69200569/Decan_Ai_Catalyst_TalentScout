"""API routes for the talent scouting pipeline."""

from fastapi import APIRouter, HTTPException
from app.schemas.schemas import (
    JDInput, ParsedJD, Candidate, MatchResult,
    ConversationResult, InterestResult, RankedCandidate, PipelineResponse,
)
from app.agents.jd_parser import parse_jd
from app.agents.candidate_matcher import discover_candidates, compute_match
from app.agents.conversation_engine import simulate_conversation
from app.agents.scoring_engine import compute_interest_score, rank_candidates
from app.core.config import settings

router = APIRouter(prefix="/api", tags=["pipeline"])


SAMPLE_JD = """Looking for a Python Developer with 3–5 years experience, strong in Django, AWS, and REST APIs. Chennai-based or remote India. Experience in ML is a plus.

Key Responsibilities:
- Build and maintain scalable REST APIs using Django/FastAPI
- Deploy and manage services on AWS (EC2, Lambda, S3)
- Collaborate with cross-functional teams
- Write clean, tested, production-ready code

Required: Strong communication skills, problem-solving ability, and teamwork."""


@router.post("/parse-jd", response_model=ParsedJD)
async def api_parse_jd(payload: JDInput):
    """Parse a raw job description into structured JSON."""
    try:
        return parse_jd(payload.raw_text)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse JD: {str(e)}")


@router.post("/full-pipeline", response_model=PipelineResponse)
async def api_full_pipeline(payload: JDInput):
    """Run the complete talent scouting pipeline end-to-end."""
    try:
        # Step 1: Parse JD
        parsed_jd = parse_jd(payload.raw_text)

        # Step 2: Discover candidates
        candidates = discover_candidates(parsed_jd)

        # Step 3: Match scoring
        match_results = [compute_match(c, parsed_jd) for c in candidates]

        # Step 4: Simulate conversations
        match_map = {mr.candidate_name: mr.match_score for mr in match_results}
        conversations = [
            simulate_conversation(c, parsed_jd, match_map.get(c.name, 50))
            for c in candidates
        ]

        # Step 5: Interest scoring
        interest_results = [compute_interest_score(conv) for conv in conversations]

        # Step 6: Final ranking
        ranked = rank_candidates(match_results, interest_results, conversations)

        return PipelineResponse(
            parsed_jd=parsed_jd,
            candidates=candidates,
            match_results=match_results,
            conversations=conversations,
            interest_results=interest_results,
            ranked_shortlist=ranked,
            mode="demo" if settings.is_demo else "llm",
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")


@router.get("/demo", response_model=PipelineResponse)
async def api_demo():
    """Run the full pipeline with a pre-loaded sample JD."""
    payload = JDInput(raw_text=SAMPLE_JD)
    return await api_full_pipeline(payload)


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "mode": "demo" if settings.is_demo else "llm",
    }
