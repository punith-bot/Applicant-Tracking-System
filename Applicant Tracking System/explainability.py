"""
explainability.py
─────────────────
Generates fact-based natural language reasoning per candidate.

Format (top candidates):
  "{title} at {company}, {yoe}y exp; {career_line}
   skills: {skill_list};
   JD coverage: {n}/{total} ({categories}); GitHub {score}/100."

Format (low-ranked):
  "concerns: missing {skills}; notice {days}d"
"""

from __future__ import annotations
from candidate_ingestion import CandidateRecord
from jd_parser import JDSchema
from scoring_engine import ScoreBreakdown


def _find_matched_skills(record: CandidateRecord, jd: JDSchema) -> tuple[list[str], list[str]]:
    candidate_skills = set(record.skill_names_lower)
    matched = []
    missing = []
    for s in jd.must_have_skills:
        if any(jd.match_skill_to_list(cs, [s]) for cs in candidate_skills):
            matched.append(s)
        else:
            missing.append(s)
    return matched, missing


def _relevant_skills(record: CandidateRecord, jd: JDSchema, max_count: int = 5) -> list[str]:
    """Return top N relevant skills (matched must-have + nice-to-have)."""
    all_jd_skills = set(jd.must_have_skills) | set(jd.nice_to_have_skills)
    matched = []
    for s in record.skills:
        if any(jd.match_skill_to_list(s.name, [js]) for js in all_jd_skills):
            matched.append(s.name)
        if len(matched) >= max_count:
            break
    return matched or record.skill_names_lower[:3]


def _career_line(record: CandidateRecord) -> str:
    """Extract career path: current title + recent roles."""
    parts = []
    if record.current_title:
        parts.append(record.current_title)
        if record.current_company:
            parts[-1] += f" at {record.current_company}"
    for job in record.career_history[:2]:
        if job.title.lower() != (record.current_title or "").lower():
            parts.append(job.title)
    return "; ".join(parts)


def generate_reasoning(record: CandidateRecord, jd: JDSchema,
                       breakdown: ScoreBreakdown) -> str:
    yoe = record.years_of_experience
    matched, missing = _find_matched_skills(record, jd)

    if breakdown["final_score"] >= 0.10:
        title_company = record.current_title or record.headline or "Professional"
        if record.current_company:
            title_company += f" at {record.current_company}"

        career = _career_line(record)
        skills = _relevant_skills(record, jd)
        skills_str = ", ".join(skills)

        matched_cats = ", ".join(matched) if matched else "none"
        jd_coverage = f"{len(matched)}/{len(jd.must_have_skills)} ({matched_cats})"

        github = ""
        if record.signals and record.signals.github_activity_score >= 0:
            g = record.signals.github_activity_score
            g_display = int(g * 100) if g < 1 else int(g)
            github = f"; GitHub {g_display}/100"

        text = f"{title_company}, {yoe:.1f}y exp"
        if career:
            text += f"; {career}"
        text += f"; skills: {skills_str}; JD coverage: {jd_coverage}{github}."
    else:
        # Low-ranked: honest concerns
        concerns = []
        if missing:
            concerns.append(f"missing: {', '.join(missing[:3])}")
        if record.signals and record.signals.notice_period_days > 60:
            concerns.append(f"notice {record.signals.notice_period_days}d")
        if not concerns:
            concerns.append(f"low JD fit ({len(matched)}/{len(jd.must_have_skills)} skills)")
        text = "concerns: " + "; ".join(concerns)

    if len(text) > 280:
        text = text[:277] + "..."

    return text
