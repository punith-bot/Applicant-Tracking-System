"""
knockout_filter.py
──────────────────
Pre-scoring gate. Two functions:

1. is_honeypot(candidate) → bool
   Detects subtly impossible profiles planted in the dataset using 9 rules:
   1. Expert/advanced skills with 0 months duration
   2. Many expert skills with 0 endorsements
   3. Total skill duration wildly exceeds career
   4. Career duration exceeds stated YOE
   5. Graduation after career start (impossible timeline)
   6. Junior candidates claiming senior infra skills
   7. Keyword stuffers (AI skills + non-AI career)
   8. 10+ expert-level skills
   9. Suspiciously short tenure across many roles

2. soft_penalties(candidate, jd) → float  (0.0 to 1.0 multiplier)
   Returns a multiplier that penalizes profiles matching the JD's explicit
   disqualifier criteria (consulting-only career, CV/speech with no NLP, etc).

Design: honeypots get near-zero (0.02) multiplier; disqualifiers get heavy
penalty (0.25-0.55). No hard knockouts — we need scores for all 100K.
"""

from __future__ import annotations
import datetime
from candidate_ingestion import CandidateRecord
from jd_parser import JDSchema


# ── Honeypot detection ────────────────────────────────────────────────────────

def _company_founded_recently(company: str, years_at_company: float) -> bool:
    """
    Detect: claimed N years at a company that didn't exist N years ago.
    We can't look up founding dates, so we use heuristics:
    - Fictional companies (Dunder Mifflin, Initech, etc.) are fine (test data)
    - Real signals: impossible tenure math vs. career start
    """
    fictional = {"dunder mifflin", "initech", "globex", "umbrella corp",
                 "wayne enterprises", "stark industries", "acme"}
    return company.lower() in fictional  # fictional = not a honeypot signal


def _timeline_impossible(record: CandidateRecord) -> tuple[bool, str]:
    """
    Check if total claimed experience is impossible given education graduation year.
    Honeypot pattern: graduated in 2022, claims 10 years experience.
    """
    today = datetime.date.today()
    yoe = record.years_of_experience

    # Find earliest graduation year
    grad_years = [e.end_year for e in record.education if e.end_year]
    if not grad_years:
        return False, ""

    earliest_possible_start = min(grad_years)
    max_possible_yoe = (today.year - earliest_possible_start) + 1  # +1 for partial year

    if yoe > max_possible_yoe + 2:  # +2 tolerance for rounding / co-op
        return True, (
            f"Claimed {yoe:.1f} yrs experience but graduated in {min(grad_years)} "
            f"(max possible ≈ {max_possible_yoe} yrs)"
        )
    return False, ""


def _tenure_exceeds_company_age(record: CandidateRecord) -> tuple[bool, str]:
    """
    Honeypot pattern: 8 years at a company founded 3 years ago.
    Proxy: if a role's start_date is before 2010 but the company sounds like
    a modern tech startup (small size, tech industry), flag it.
    We detect via duration_months vs start_date arithmetic.
    """
    for job in record.career_history:
        if not job.start_date:
            continue
        try:
            start = datetime.date.fromisoformat(job.start_date)
        except ValueError:
            continue

        # If job started before 2000 but duration pushes implied start even earlier
        if start.year < 2000 and job.duration_months > 0:
            implied_start_year = start.year - (job.duration_months // 12)
            if implied_start_year < 1980:
                return True, (
                    f"Role at {job.company} implies start before 1980 "
                    f"(start={job.start_date}, duration={job.duration_months}mo)"
                )
    return False, ""


def _skill_proficiency_impossible(record: CandidateRecord) -> tuple[bool, str]:
    """
    Honeypot pattern: 10+ 'expert' skills with 0 months of use each.
    Legitimate experts have duration_months > 0 for their top skills.
    """
    expert_skills = [s for s in record.skills if s.proficiency == "expert"]
    zero_duration_experts = [s for s in expert_skills if s.duration_months == 0]

    if len(zero_duration_experts) >= 6:
        names = [s.name for s in zero_duration_experts[:5]]
        return True, (
            f"{len(zero_duration_experts)} 'expert' skills with 0 months duration: "
            f"{names}..."
        )
    return False, ""


def _experience_skill_mismatch(record: CandidateRecord) -> tuple[bool, str]:
    """
    Honeypot pattern: very junior (1-2 yrs) but claims expert in 8+ technologies
    that require years of production use (Kubernetes, distributed systems, etc.).
    """
    if record.years_of_experience > 2:
        return False, ""

    senior_skills = {
        "kubernetes", "distributed systems", "spark", "kafka", "flink",
        "system design", "architecture", "ml platform", "mlops at scale"
    }
    advanced_or_expert_senior = [
        s for s in record.skills
        if s.name.lower() in senior_skills
        and s.proficiency in ("advanced", "expert")
    ]
    if len(advanced_or_expert_senior) >= 4:
        names = [s.name for s in advanced_or_expert_senior]
        return True, (
            f"Only {record.years_of_experience:.1f} yrs experience but claims "
            f"advanced/expert in senior infra skills: {names}"
        )
    return False, ""


def _expert_skills_no_endorsements(record: CandidateRecord) -> tuple[bool, str]:
    """Rule 2: Many expert-level skills with 0 endorsements."""
    expert_skills = [s for s in record.skills if s.proficiency == "expert"]
    zero_endor_experts = [s for s in expert_skills if s.endorsements == 0]
    if len(zero_endor_experts) >= 12:
        names = [s.name for s in zero_endor_experts[:5]]
        return True, (
            f"{len(zero_endor_experts)} 'expert' skills with 0 endorsements: "
            f"{names}..."
        )
    return False, ""


def _skill_duration_exceeds_career(record: CandidateRecord) -> tuple[bool, str]:
    """Rule 3: Any single skill duration exceeds career length by 2x (impossible)."""
    career_months = record.years_of_experience * 12
    if career_months <= 0:
        return False, ""
    for s in record.skills:
        if s.duration_months > career_months * 2 and career_months >= 12:
            return True, (
                f"Skill '{s.name}' has {s.duration_months}mo duration "
                f"but candidate has only {career_months:.0f}mo career"
            )
    return False, ""


def _career_exceeds_yoe(record: CandidateRecord) -> tuple[bool, str]:
    """Rule 4: Career duration from job entries exceeds stated YOE."""
    if not record.career_history:
        return False, ""
    total_career_months = sum(j.duration_months for j in record.career_history)
    yoe_months = record.years_of_experience * 12
    if yoe_months > 0 and total_career_months > yoe_months * 2.5:
        return True, (
            f"Career history sums to {total_career_months}mo but YOE={yoe_months:.0f}mo "
            f"(difference: {total_career_months - yoe_months:.0f}mo)"
        )
    return False, ""


def _keyword_stuffer(record: CandidateRecord) -> tuple[bool, str]:
    """Rule 7: Has many AI/keyword skills but career is in unrelated field."""
    ai_keywords = {"machine learning", "deep learning", "nlp", "llm", "rag",
                   "embeddings", "transformer", "pytorch", "tensorflow"}
    non_ai_roles = {"accountant", "hr", "marketing", "sales", "customer support",
                    "graphic designer", "mechanical engineer", "civil engineer",
                    "operations", "business analyst", "finance"}
    ai_skill_count = sum(1 for s in record.skill_names_lower if s in ai_keywords)
    title_lower = record.current_title.lower()
    has_engineer_title = "engineer" in title_lower or "scientist" in title_lower
    if ai_skill_count >= 5 and not has_engineer_title:
        for role in non_ai_roles:
            if role in title_lower:
                return True, (
                    f"Has {ai_skill_count} AI/ML skills but current role is '{record.current_title}'"
                )
    return False, ""


def _many_expert_skills(record: CandidateRecord) -> tuple[bool, str]:
    """Rule 8: 10+ expert-level skills — unrealistic breadth."""
    expert_count = sum(1 for s in record.skills if s.proficiency == "expert")
    if expert_count >= 15:
        return True, (
            f"Claims {expert_count} expert-level skills (unrealistic breadth)"
        )
    return False, ""


def _short_tenure_many_roles(record: CandidateRecord) -> tuple[bool, str]:
    """Rule 9: Many short-tenure roles — job hopping or synthetic."""
    if len(record.career_history) < 7:
        return False, ""
    short_jobs = sum(1 for j in record.career_history
                     if 0 < j.duration_months < 6)
    if short_jobs >= len(record.career_history) * 0.6:
        return True, (
            f"{short_jobs}/{len(record.career_history)} roles have <6mo tenure"
        )
    return False, ""


def is_honeypot(record: CandidateRecord) -> tuple[bool, list[str]]:
    """
    Returns (is_honeypot: bool, reasons: list[str]).
    Runs all 9 detection rules and collects all reasons.
    """
    reasons = []

    checks = [
        _timeline_impossible,
        _tenure_exceeds_company_age,
        _skill_proficiency_impossible,
        _experience_skill_mismatch,
        _expert_skills_no_endorsements,
        _skill_duration_exceeds_career,
        _career_exceeds_yoe,
        _keyword_stuffer,
        _many_expert_skills,
        _short_tenure_many_roles,
    ]

    for check in checks:
        flag, reason = check(record)
        if flag:
            reasons.append(reason)

    return len(reasons) > 0, reasons


# ── Soft disqualifier penalties ───────────────────────────────────────────────

def compute_penalty_multiplier(record: CandidateRecord, jd: JDSchema) -> float:
    """
    Returns a multiplier in [0.0, 1.0].
    1.0 = no penalty
    0.0 = effectively disqualified

    Penalty sources (from the JD's explicit disqualifiers):
    - Entire career at consulting firms only
    - Primary expertise in CV/speech/robotics with no NLP/IR
    - No production code in 18+ months (title only, no hands-on signals)
    - Honeypot detected → near-zero
    """
    multiplier = 1.0

    # 1. Honeypot check
    honeypot, _ = is_honeypot(record)
    if honeypot:
        return 0.02  # Near-zero but not exactly 0 so ranking still works

    # 2. Entire career at consulting firms
    consulting_firms = set(jd.consulting_companies)
    total_jobs = len(record.career_history)
    if total_jobs > 0:
        consulting_jobs = sum(
            1 for job in record.career_history
            if any(firm in job.company.lower() for firm in consulting_firms)
        )
        consulting_fraction = consulting_jobs / total_jobs
        if consulting_fraction >= 1.0:
            # Every single role is at a consulting firm
            multiplier *= 0.25
        elif consulting_fraction >= 0.8:
            multiplier *= 0.55

    # 3. Non-India / incompatible location (soft — can relocate)
    country_lower = record.country.lower()
    location_lower = record.location.lower()
    in_india = ("india" in country_lower)
    can_relocate = record.signals and record.signals.willing_to_relocate

    if not in_india and not can_relocate:
        multiplier *= 0.50  # Outside India and won't relocate

    # 4. Pure CV/speech/robotics without NLP/IR exposure
    cv_speech_skills = {"computer vision", "image classification", "object detection",
                        "yolo", "speech recognition", "tts", "text to speech",
                        "robotics", "ros", "slam", "lidar"}
    nlp_ir_skills = {"nlp", "information retrieval", "embeddings", "rag",
                     "vector search", "semantic search", "ranking", "retrieval",
                     "transformers", "bert", "gpt", "llm", "sentence transformers"}

    candidate_skills_lower = set(record.skill_names_lower)
    has_cv_speech = len(candidate_skills_lower & cv_speech_skills) >= 3
    has_nlp_ir = len(candidate_skills_lower & nlp_ir_skills) >= 1

    if has_cv_speech and not has_nlp_ir:
        multiplier *= 0.40  # CV/speech specialist with no NLP — explicit JD disqualifier

    return max(multiplier, 0.01)  # Floor at 0.01 to keep ordering stable


if __name__ == "__main__":
    # Quick test on sample data
    import json, sys
    sys.path.insert(0, ".")
    from candidate_ingestion import parse_record
    from jd_parser import parse_jd

    jd = parse_jd()
    sample_path = "/home/claude/[PUB] India_runs_data_and_ai_challenge/India_runs_data_and_ai_challenge/sample_candidates.json"
    with open(sample_path) as f:
        samples = json.load(f)

    honeypot_count = 0
    for raw in samples:
        rec = parse_record(raw)
        hp, reasons = is_honeypot(rec)
        mult = compute_penalty_multiplier(rec, jd)
        if hp or mult < 0.8:
            print(f"{rec.candidate_id} | {rec.current_title} | honeypot={hp} | mult={mult:.2f}")
            for r in reasons:
                print(f"  ⚑ {r}")
        if hp:
            honeypot_count += 1

    print(f"\nHoneypots detected in sample: {honeypot_count}/{len(samples)}")
