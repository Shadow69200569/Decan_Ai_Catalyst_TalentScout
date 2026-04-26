"""Scoring Engine — Computes interest scores and final rankings."""

from app.schemas.schemas import (
    ConversationResult, InterestResult, MatchResult,
    RankedCandidate,
)


def compute_interest_score(conversation: ConversationResult) -> InterestResult:
    """Compute interest score (0–100) from conversation signals."""
    score = 0.0
    reasons = []

    intent = conversation.candidate_intent

    # ── Intent-based scoring ────────────────────────────────
    if intent == "active":
        score += 40
        reasons.append("Actively looking for new opportunities (+40)")
    elif intent == "passive":
        score += 20
        reasons.append("Open but not actively searching (+20)")
    else:
        score += 5
        reasons.append("Not currently interested (+5)")

    # ── Engagement analysis ─────────────────────────────────
    candidate_turns = [t for t in conversation.turns if t.speaker != "Recruiter"]
    avg_length = sum(len(t.message) for t in candidate_turns) / max(len(candidate_turns), 1)

    if avg_length > 100:
        score += 25
        reasons.append("High engagement — detailed responses (+25)")
    elif avg_length > 50:
        score += 15
        reasons.append("Moderate engagement (+15)")
    else:
        score += 5
        reasons.append("Brief responses (+5)")

    # ── Positive signals ────────────────────────────────────
    all_text = " ".join(t.message.lower() for t in candidate_turns)

    positive_signals = {
        "available": 10,
        "interested": 10,
        "looking forward": 10,
        "sounds interesting": 8,
        "aligns well": 8,
        "exciting": 5,
        "appealing": 5,
        "open to": 8,
    }
    for signal, pts in positive_signals.items():
        if signal in all_text:
            score += pts
            reasons.append(f"Positive signal: '{signal}' (+{pts})")

    # ── Negative signals ────────────────────────────────────
    negative_signals = {
        "not looking": -10,
        "not interested": -15,
        "happy with": -8,
        "committed": -8,
        "not the direction": -10,
    }
    for signal, pts in negative_signals.items():
        if signal in all_text:
            score += pts
            reasons.append(f"Negative signal: '{signal}' ({pts})")

    # ── Availability signal ─────────────────────────────────
    if any(word in all_text for word in ["30-day", "notice period", "immediately", "available"]):
        score += 10
        reasons.append("Mentioned availability timeline (+10)")

    score = round(max(0, min(100, score)), 1)

    return InterestResult(
        candidate_name=conversation.candidate_name,
        interest_score=score,
        reason=" | ".join(reasons[:5]),  # Top 5 reasons
    )


def rank_candidates(
    match_results: list[MatchResult],
    interest_results: list[InterestResult],
    conversations: list[ConversationResult],
) -> list[RankedCandidate]:
    """Produce the final ranked shortlist sorted by combined score."""

    # Build lookup maps
    interest_map = {r.candidate_name: r for r in interest_results}
    conv_map = {c.candidate_name: c for c in conversations}

    ranked = []
    for mr in match_results:
        ir = interest_map.get(mr.candidate_name)
        conv = conv_map.get(mr.candidate_name)

        interest = ir.interest_score if ir else 0
        combined = round(0.6 * mr.match_score + 0.4 * interest, 1)

        # Build summary
        summary_parts = [mr.reason]
        if ir:
            summary_parts.append(f"Interest: {ir.reason.split('|')[0].strip()}")

        # Conversation snippet (first 2 turns)
        snippet = ""
        if conv and conv.turns:
            snippet_turns = conv.turns[:2]
            snippet = " | ".join(f"{t.speaker}: {t.message[:80]}..." if len(t.message) > 80 else f"{t.speaker}: {t.message}" for t in snippet_turns)

        ranked.append(RankedCandidate(
            name=mr.candidate_name,
            match_score=mr.match_score,
            interest_score=interest,
            combined_score=combined,
            summary=" ".join(summary_parts),
            conversation_snippet=snippet,
        ))

    ranked.sort(key=lambda r: r.combined_score, reverse=True)
    return ranked
