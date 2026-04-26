"""Conversation Engine — Simulates recruiter-candidate dialogues."""

import random
from app.schemas.schemas import Candidate, ParsedJD, ConversationTurn, ConversationResult


def simulate_conversation(candidate: Candidate, parsed_jd: ParsedJD, match_score: float) -> ConversationResult:
    """Generate a realistic 3–5 turn recruiter-candidate conversation."""

    # Determine candidate persona based on profile
    if candidate.open_to_work and match_score >= 70:
        intent = "active"
    elif candidate.open_to_work or match_score >= 50:
        intent = "passive"
    else:
        intent = "not_interested"

    turns = _build_conversation(candidate, parsed_jd, intent)

    return ConversationResult(
        candidate_name=candidate.name,
        turns=turns,
        candidate_intent=intent,
    )


def _build_conversation(candidate: Candidate, jd: ParsedJD, intent: str) -> list[ConversationTurn]:
    """Build conversation turns based on candidate intent."""

    role = jd.role
    company = "our client"
    name = candidate.name.split()[0]

    if intent == "active":
        return _active_conversation(name, candidate, role, company, jd)
    elif intent == "passive":
        return _passive_conversation(name, candidate, role, company, jd)
    else:
        return _not_interested_conversation(name, candidate, role, company)


def _active_conversation(name, candidate, role, company, jd) -> list[ConversationTurn]:
    skills_mention = ", ".join(candidate.skills[:3])
    return [
        ConversationTurn(
            speaker="Recruiter",
            message=f"Hi {name}, I came across your profile and was impressed by your work as a {candidate.current_role}. We have an exciting {role} opportunity with {company}. Would you be open to discussing it?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message=f"Hi! Thanks for reaching out. Yes, I'm actively exploring new opportunities. The {role} role sounds interesting — could you share more about the team and tech stack?"
        ),
        ConversationTurn(
            speaker="Recruiter",
            message=f"Absolutely! The team works primarily with {', '.join(jd.tech_stack[:4])}. The role involves {jd.key_responsibilities[0] if jd.key_responsibilities else 'building scalable backend systems'}. What's your current notice period?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message=f"That aligns well with my experience in {skills_mention}. I have a 30-day notice period but could negotiate for the right opportunity. What's the compensation range?"
        ),
        ConversationTurn(
            speaker="Recruiter",
            message=f"Great to hear! I'll share the detailed JD and compensation details over email. Would you be available for a technical discussion this week?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message="Yes, I'm available Thursday or Friday afternoon. Looking forward to it!"
        ),
    ]


def _passive_conversation(name, candidate, role, company, jd) -> list[ConversationTurn]:
    return [
        ConversationTurn(
            speaker="Recruiter",
            message=f"Hi {name}, I noticed your recent work — {candidate.recent_activity}. We're hiring for a {role} position that could be a great fit. Would you be open to a quick chat?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message=f"Thanks for reaching out. I'm not actively looking, but I'm always open to hearing about interesting opportunities. What makes this role different?"
        ),
        ConversationTurn(
            speaker="Recruiter",
            message=f"Fair question. The role involves working with {', '.join(jd.tech_stack[:3])} and the team is solving some challenging problems. The position is {jd.location}. Would that work for you?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message=f"The tech stack is appealing. I'm currently based in {candidate.location}, so location could work. Let me think about it — can you send me the full details?"
        ),
        ConversationTurn(
            speaker="Recruiter",
            message="Of course! I'll send over the complete role description. No pressure — take your time and let me know if you'd like to explore further."
        ),
    ]


def _not_interested_conversation(name, candidate, role, company) -> list[ConversationTurn]:
    reasons = [
        "I recently started a new role and I'm quite happy with where I am.",
        "I'm committed to my current project for at least another year.",
        f"I appreciate the outreach, but {role} isn't the direction I'm looking to go right now.",
    ]
    return [
        ConversationTurn(
            speaker="Recruiter",
            message=f"Hi {name}, I came across your profile and thought you might be a great fit for a {role} position. Would you be interested in learning more?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message=f"Hi, thanks for thinking of me. {random.choice(reasons)}"
        ),
        ConversationTurn(
            speaker="Recruiter",
            message="Completely understand! Would it be okay to stay in touch for future opportunities that might align better with your plans?"
        ),
        ConversationTurn(
            speaker=candidate.name,
            message="Sure, feel free to connect on LinkedIn. I'll keep you in mind if things change on my end."
        ),
    ]
