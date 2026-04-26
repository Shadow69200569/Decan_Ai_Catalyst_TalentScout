"""JD Parser Agent — Extracts structured data from raw job descriptions."""

import re
from app.schemas.schemas import ParsedJD


# ── Common skill / keyword dictionaries ─────────────────────

TECH_KEYWORDS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "ruby",
    "react", "angular", "vue", "next.js", "node.js", "express", "django", "flask",
    "fastapi", "spring", "rails", "laravel", "aws", "azure", "gcp", "docker",
    "kubernetes", "terraform", "jenkins", "ci/cd", "git", "linux", "sql", "nosql",
    "mongodb", "postgresql", "mysql", "redis", "elasticsearch", "kafka", "rabbitmq",
    "graphql", "rest", "rest api", "rest apis", "grpc", "microservices",
    "machine learning", "ml", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "spark", "hadoop",
    "tableau", "power bi", "figma", "sketch", "adobe xd",
]

SOFT_SKILL_KEYWORDS = [
    "communication", "leadership", "teamwork", "problem solving", "problem-solving",
    "analytical", "creative", "adaptable", "time management", "collaboration",
    "mentoring", "presentation", "negotiation", "critical thinking", "self-motivated",
    "detail-oriented", "ownership", "stakeholder management",
]

NICE_TO_HAVE_SIGNALS = ["plus", "nice to have", "preferred", "bonus", "advantage", "good to have", "desirable"]


def parse_jd(raw_text: str) -> ParsedJD:
    """Parse a raw job description into structured fields."""
    text_lower = raw_text.lower()

    role = _extract_role(raw_text)
    experience = _extract_experience(text_lower)
    location = _extract_location(raw_text)
    must_have, nice_to_have = _extract_skills(raw_text, text_lower)
    tech_stack = _extract_tech_stack(text_lower)
    soft_skills = _extract_soft_skills(text_lower)
    responsibilities = _extract_responsibilities(raw_text)

    return ParsedJD(
        role=role,
        must_have_skills=must_have,
        nice_to_have_skills=nice_to_have,
        experience_required=experience,
        location=location,
        tech_stack=tech_stack,
        soft_skills=soft_skills,
        key_responsibilities=responsibilities,
    )


def _extract_role(text: str) -> str:
    """Extract role title from the first meaningful line or keyword match."""
    role_patterns = [
        r"(?:looking for|hiring|seeking|need)\s+(?:a|an)\s+(.+?)(?:\s+with|\s+who|\.|,)",
        r"(?:role|position|title)\s*:\s*(.+?)(?:\n|\.|,)",
        r"^(.+?developer|.+?engineer|.+?architect|.+?manager|.+?designer|.+?analyst)",
    ]
    for pattern in role_patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            role = match.group(1).strip().rstrip(".,")
            if len(role) < 80:
                return role.title()
    # Fallback: first line
    first_line = text.strip().split("\n")[0].strip()
    return first_line[:80].title() if first_line else "Software Developer"


def _extract_experience(text: str) -> str:
    """Extract experience range."""
    patterns = [
        r"(\d+)\s*[-–to]+\s*(\d+)\s*(?:years|yrs|yr)",
        r"(\d+)\+?\s*(?:years|yrs|yr)",
        r"(?:experience|exp)\s*:\s*(\d+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            groups = match.groups()
            if len(groups) == 2:
                return f"{groups[0]}-{groups[1]} years"
            return f"{groups[0]}+ years"
    return "Not specified"


def _extract_location(text: str) -> str:
    """Extract location / remote preference."""
    location_patterns = [
        r"(?:location|based in|based out of)\s*:\s*(.+?)(?:\n|\.|,|$)",
        r"((?:chennai|bangalore|bengaluru|hyderabad|mumbai|delhi|pune|kolkata|noida|gurgaon|gurugram)[\w\s-]*(?:remote)?)",
        r"(remote\s*(?:india|us|usa|uk|global|friendly)?)",
    ]
    locations = []
    for pattern in location_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        locations.extend([m.strip().rstrip(".,") for m in matches])
    if locations:
        return ", ".join(dict.fromkeys(locations))  # deduplicate, preserve order
    if "remote" in text.lower():
        return "Remote"
    return "Not specified"


def _extract_skills(text: str, text_lower: str) -> tuple[list[str], list[str]]:
    """Split skills into must-have and nice-to-have."""
    found_tech = [kw for kw in TECH_KEYWORDS if re.search(r"\b" + re.escape(kw) + r"\b", text_lower)]
    must_have = []
    nice_to_have = []

    for skill in found_tech:
        # Check if the skill appears near a nice-to-have signal
        idx = text_lower.find(skill)
        surrounding = text_lower[max(0, idx - 60): idx + len(skill) + 60]
        if any(signal in surrounding for signal in NICE_TO_HAVE_SIGNALS):
            nice_to_have.append(skill.title())
        else:
            must_have.append(skill.title())

    return must_have or ["Python"], nice_to_have


def _extract_tech_stack(text: str) -> list[str]:
    """Extract technology stack mentions."""
    found = [kw.title() for kw in TECH_KEYWORDS if re.search(r"\b" + re.escape(kw) + r"\b", text)]
    return list(dict.fromkeys(found)) or ["Python"]


def _extract_soft_skills(text: str) -> list[str]:
    """Extract soft skill mentions."""
    found = [kw.title() for kw in SOFT_SKILL_KEYWORDS if re.search(r"\b" + re.escape(kw) + r"\b", text)]
    return list(dict.fromkeys(found)) or ["Communication", "Teamwork"]


def _extract_responsibilities(text: str) -> list[str]:
    """Extract key responsibilities as bullet points."""
    resp_section = re.search(
        r"(?:responsibilities|what you.ll do|key duties|your role)\s*:?\s*\n((?:[-•*]\s*.+\n?)+)",
        text, re.IGNORECASE
    )
    if resp_section:
        lines = resp_section.group(1).strip().split("\n")
        return [re.sub(r"^[-•*]\s*", "", line).strip() for line in lines if line.strip()]
    return []
