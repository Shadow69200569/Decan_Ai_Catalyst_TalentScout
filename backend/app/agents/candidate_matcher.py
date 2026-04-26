"""Candidate Matcher Agent — Generates candidates and computes match scores."""

import random
from app.schemas.schemas import Candidate, MatchResult, ScoreBreakdown, ParsedJD


# ── Demo Candidate Pool ────────────────────────────────────

DEMO_CANDIDATES = [
    Candidate(
        name="Ananya Sharma",
        current_role="Senior Python Developer",
        experience_years=4.5,
        skills=["Python", "Django", "AWS", "Flask", "PostgreSQL", "REST APIs", "Docker"],
        location="Chennai",
        recent_activity="Contributed to open-source Django REST framework plugin",
        open_to_work=True,
    ),
    Candidate(
        name="Rahul Menon",
        current_role="Full Stack Developer",
        experience_years=3.0,
        skills=["Python", "React", "Node.js", "Docker", "MongoDB", "REST APIs"],
        location="Bangalore (Remote OK)",
        recent_activity="Published article on microservices architecture",
        open_to_work=True,
    ),
    Candidate(
        name="Priya Nair",
        current_role="ML Engineer",
        experience_years=5.0,
        skills=["Python", "TensorFlow", "AWS", "Scikit-Learn", "Pandas", "FastAPI"],
        location="Hyderabad",
        recent_activity="Presented at PyCon India on ML pipelines",
        open_to_work=False,
    ),
    Candidate(
        name="Vikram Desai",
        current_role="Backend Engineer",
        experience_years=2.5,
        skills=["Python", "FastAPI", "Redis", "PostgreSQL", "Linux"],
        location="Pune (Remote OK)",
        recent_activity="Built a high-throughput event processing system",
        open_to_work=True,
    ),
    Candidate(
        name="Sneha Iyer",
        current_role="DevOps & Python Developer",
        experience_years=6.0,
        skills=["Python", "AWS", "Terraform", "Docker", "Kubernetes", "Django", "CI/CD"],
        location="Chennai",
        recent_activity="Led migration of monolith to microservices on AWS",
        open_to_work=False,
    ),
    Candidate(
        name="Arjun Reddy",
        current_role="Software Engineer",
        experience_years=3.5,
        skills=["Java", "Spring Boot", "Python", "SQL", "REST APIs"],
        location="Hyderabad",
        recent_activity="Completed AWS Solutions Architect certification",
        open_to_work=True,
    ),
    Candidate(
        name="Meera Krishnan",
        current_role="Data Engineer",
        experience_years=4.0,
        skills=["Python", "Spark", "AWS", "Kafka", "SQL", "Airflow"],
        location="Chennai (Remote OK)",
        recent_activity="Optimized data pipeline reducing latency by 40%",
        open_to_work=True,
    ),
    Candidate(
        name="Karthik Bhat",
        current_role="Frontend Developer",
        experience_years=3.0,
        skills=["React", "TypeScript", "Next.js", "CSS", "Figma"],
        location="Bangalore",
        recent_activity="Redesigned company dashboard increasing user engagement",
        open_to_work=True,
    ),
]


def discover_candidates(parsed_jd: ParsedJD, count: int = 8) -> list[Candidate]:
    """Return demo candidates relevant to the JD."""
    jd_skills = set(s.lower() for s in parsed_jd.must_have_skills + parsed_jd.nice_to_have_skills + parsed_jd.tech_stack)

    # Score each candidate by rough relevance and sort
    scored = []
    for c in DEMO_CANDIDATES:
        overlap = len(set(s.lower() for s in c.skills) & jd_skills)
        scored.append((overlap, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:count]]


def compute_match(candidate: Candidate, parsed_jd: ParsedJD) -> MatchResult:
    """Compute a detailed match score for a candidate against the parsed JD."""

    # ── Skill Overlap (40%) ─────────────────────────────────
    jd_skills = set(s.lower() for s in parsed_jd.must_have_skills + parsed_jd.nice_to_have_skills)
    cand_skills = set(s.lower() for s in candidate.skills)
    if jd_skills:
        skill_score = min(100, (len(cand_skills & jd_skills) / len(jd_skills)) * 100)
    else:
        skill_score = 50.0

    # ── Experience Match (20%) ──────────────────────────────
    exp_str = parsed_jd.experience_required.lower()
    import re
    nums = re.findall(r"(\d+(?:\.\d+)?)", exp_str)
    if len(nums) >= 2:
        req_min, req_max = float(nums[0]), float(nums[1])
    elif len(nums) == 1:
        req_min = float(nums[0])
        req_max = req_min + 2
    else:
        req_min, req_max = 0, 99

    if req_min <= candidate.experience_years <= req_max:
        exp_score = 100.0
    elif candidate.experience_years < req_min:
        diff = req_min - candidate.experience_years
        exp_score = max(0, 100 - diff * 25)
    else:
        diff = candidate.experience_years - req_max
        exp_score = max(0, 100 - diff * 15)  # over-qualified is less penalised

    # ── Tech Stack Alignment (20%) ──────────────────────────
    jd_tech = set(s.lower() for s in parsed_jd.tech_stack)
    if jd_tech:
        tech_score = min(100, (len(cand_skills & jd_tech) / len(jd_tech)) * 100)
    else:
        tech_score = 50.0

    # ── Location Fit (10%) ──────────────────────────────────
    jd_loc = parsed_jd.location.lower()
    cand_loc = candidate.location.lower()
    if "remote" in jd_loc or "remote" in cand_loc:
        loc_score = 90.0
    elif any(city in cand_loc for city in jd_loc.split(",")):
        loc_score = 100.0
    elif any(city.strip() in cand_loc for city in jd_loc.replace("or", ",").split(",")):
        loc_score = 100.0
    else:
        # Check city-level match
        jd_cities = set(re.findall(r"[a-z]+", jd_loc))
        cand_cities = set(re.findall(r"[a-z]+", cand_loc))
        if jd_cities & cand_cities:
            loc_score = 100.0
        elif "remote" in cand_loc:
            loc_score = 80.0
        else:
            loc_score = 40.0

    # ── Role Similarity (10%) ───────────────────────────────
    jd_role_words = set(parsed_jd.role.lower().split())
    cand_role_words = set(candidate.current_role.lower().split())
    common = jd_role_words & cand_role_words
    if common:
        role_score = min(100, (len(common) / max(len(jd_role_words), 1)) * 100)
    else:
        # Check if related domain
        if any(w in candidate.current_role.lower() for w in ["developer", "engineer", "programmer"]):
            role_score = 60.0
        else:
            role_score = 30.0

    # ── Weighted Total ──────────────────────────────────────
    breakdown = ScoreBreakdown(
        skill_overlap=round(skill_score, 1),
        experience_match=round(exp_score, 1),
        tech_stack_alignment=round(tech_score, 1),
        location_fit=round(loc_score, 1),
        role_similarity=round(role_score, 1),
    )

    total = (
        skill_score * 0.4
        + exp_score * 0.2
        + tech_score * 0.2
        + loc_score * 0.1
        + role_score * 0.1
    )
    total = round(min(100, total), 1)

    reason = _generate_reason(candidate, parsed_jd, breakdown, total)

    return MatchResult(
        candidate_name=candidate.name,
        match_score=total,
        reason=reason,
        breakdown=breakdown,
    )


def _generate_reason(candidate: Candidate, jd: ParsedJD, bd: ScoreBreakdown, total: float) -> str:
    """Generate a human-readable explanation of the match."""
    parts = []

    jd_skills = set(s.lower() for s in jd.must_have_skills)
    cand_skills = set(s.lower() for s in candidate.skills)
    matched = cand_skills & jd_skills
    missing = jd_skills - cand_skills

    if matched:
        parts.append(f"Strong skill match in {', '.join(s.title() for s in list(matched)[:4])}")
    if missing:
        parts.append(f"Missing: {', '.join(s.title() for s in list(missing)[:3])}")

    if bd.experience_match >= 90:
        parts.append(f"{candidate.experience_years} yrs experience aligns well with requirement")
    elif bd.experience_match < 50:
        parts.append(f"Experience ({candidate.experience_years} yrs) is outside the preferred range")

    if bd.location_fit >= 90:
        parts.append(f"Location ({candidate.location}) is a strong fit")

    if total >= 75:
        parts.insert(0, "Excellent overall fit.")
    elif total >= 55:
        parts.insert(0, "Good fit with some gaps.")
    else:
        parts.insert(0, "Partial fit — notable gaps present.")

    return " ".join(parts)
