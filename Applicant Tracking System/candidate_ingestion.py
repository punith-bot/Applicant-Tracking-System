"""
candidate_ingestion.py
──────────────────────
Streams candidates from candidates.jsonl (or .jsonl.gz) and yields
normalized CandidateRecord objects. Handles:
  - JSONL (one JSON object per line)
  - Gzipped JSONL (.jsonl.gz)
  - The full candidate schema from Redrob dataset

Design: pure streaming — never loads all 100K candidates into RAM at once.
Each record is yielded as a lightweight Python dataclass.
"""

from __future__ import annotations
import json
import gzip
import datetime
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional


# ── Internal normalized candidate record ──────────────────────────────────────

@dataclass
class SkillRecord:
    name: str
    proficiency: str          # beginner / intermediate / advanced / expert
    endorsements: int
    duration_months: int = 0


@dataclass
class CareerEntry:
    company: str
    title: str
    start_date: str
    end_date: Optional[str]
    duration_months: int
    is_current: bool
    industry: str
    company_size: str
    description: str


@dataclass
class EducationEntry:
    institution: str
    degree: str
    field_of_study: str
    start_year: int
    end_year: int
    grade: Optional[str]
    tier: str = "unknown"      # tier_1 / tier_2 / tier_3 / tier_4 / unknown


@dataclass
class RedrobSignals:
    profile_completeness_score: float
    signup_date: str
    last_active_date: str
    open_to_work_flag: bool
    profile_views_received_30d: int
    applications_submitted_30d: int
    recruiter_response_rate: float
    avg_response_time_hours: float
    skill_assessment_scores: dict
    connection_count: int
    endorsements_received: int
    notice_period_days: int
    expected_salary_min_lpa: float
    expected_salary_max_lpa: float
    preferred_work_mode: str
    willing_to_relocate: bool
    github_activity_score: float          # -1 if no GitHub linked
    search_appearance_30d: int
    saved_by_recruiters_30d: int
    interview_completion_rate: float
    offer_acceptance_rate: float          # -1 if no offer history
    verified_email: bool
    verified_phone: bool
    linkedin_connected: bool


@dataclass
class CandidateRecord:
    candidate_id: str
    name: str
    headline: str
    summary: str
    location: str
    country: str
    years_of_experience: float
    current_title: str
    current_company: str
    current_company_size: str
    current_industry: str
    career_history: list[CareerEntry] = field(default_factory=list)
    education: list[EducationEntry] = field(default_factory=list)
    skills: list[SkillRecord] = field(default_factory=list)
    certifications: list[dict] = field(default_factory=list)
    languages: list[dict] = field(default_factory=list)
    signals: Optional[RedrobSignals] = None

    # Derived convenience props (set during ingestion)
    skill_names_lower: list[str] = field(default_factory=list)
    all_text: str = ""    # concatenated text blob for TF-IDF


def _parse_skill(raw: dict) -> SkillRecord:
    return SkillRecord(
        name=raw.get("name", ""),
        proficiency=raw.get("proficiency", "beginner"),
        endorsements=raw.get("endorsements", 0),
        duration_months=raw.get("duration_months", 0),
    )


def _parse_career(raw: dict) -> CareerEntry:
    return CareerEntry(
        company=raw.get("company", ""),
        title=raw.get("title", ""),
        start_date=raw.get("start_date", ""),
        end_date=raw.get("end_date"),
        duration_months=raw.get("duration_months", 0),
        is_current=raw.get("is_current", False),
        industry=raw.get("industry", ""),
        company_size=raw.get("company_size", ""),
        description=raw.get("description", ""),
    )


def _parse_education(raw: dict) -> EducationEntry:
    return EducationEntry(
        institution=raw.get("institution", ""),
        degree=raw.get("degree", ""),
        field_of_study=raw.get("field_of_study", ""),
        start_year=raw.get("start_year", 0),
        end_year=raw.get("end_year", 0),
        grade=raw.get("grade"),
        tier=raw.get("tier", "unknown"),
    )


def _parse_signals(raw: dict) -> RedrobSignals:
    sal = raw.get("expected_salary_range_inr_lpa", {})
    return RedrobSignals(
        profile_completeness_score=float(raw.get("profile_completeness_score", 0)),
        signup_date=raw.get("signup_date", ""),
        last_active_date=raw.get("last_active_date", ""),
        open_to_work_flag=bool(raw.get("open_to_work_flag", False)),
        profile_views_received_30d=int(raw.get("profile_views_received_30d", 0)),
        applications_submitted_30d=int(raw.get("applications_submitted_30d", 0)),
        recruiter_response_rate=float(raw.get("recruiter_response_rate", 0)),
        avg_response_time_hours=float(raw.get("avg_response_time_hours", 999)),
        skill_assessment_scores=raw.get("skill_assessment_scores", {}),
        connection_count=int(raw.get("connection_count", 0)),
        endorsements_received=int(raw.get("endorsements_received", 0)),
        notice_period_days=int(raw.get("notice_period_days", 90)),
        expected_salary_min_lpa=float(sal.get("min", 0)),
        expected_salary_max_lpa=float(sal.get("max", 0)),
        preferred_work_mode=raw.get("preferred_work_mode", "flexible"),
        willing_to_relocate=bool(raw.get("willing_to_relocate", False)),
        github_activity_score=float(raw.get("github_activity_score", -1)),
        search_appearance_30d=int(raw.get("search_appearance_30d", 0)),
        saved_by_recruiters_30d=int(raw.get("saved_by_recruiters_30d", 0)),
        interview_completion_rate=float(raw.get("interview_completion_rate", 0)),
        offer_acceptance_rate=float(raw.get("offer_acceptance_rate", -1)),
        verified_email=bool(raw.get("verified_email", False)),
        verified_phone=bool(raw.get("verified_phone", False)),
        linkedin_connected=bool(raw.get("linkedin_connected", False)),
    )


def _build_all_text(record: CandidateRecord) -> str:
    """
    Concatenate all meaningful text from a candidate record into a single
    string for TF-IDF vectorisation.
    Weight important fields by repeating them.
    """
    parts = []

    # Skills repeated twice (high signal)
    skill_text = " ".join(s.name for s in record.skills)
    parts.append(skill_text)
    parts.append(skill_text)

    # Current title repeated twice
    parts.append(record.current_title)
    parts.append(record.current_title)

    # Headline
    parts.append(record.headline)

    # Summary
    parts.append(record.summary)

    # Career descriptions
    for job in record.career_history:
        parts.append(job.title)
        parts.append(job.description)

    # Education fields
    for edu in record.education:
        parts.append(edu.degree)
        parts.append(edu.field_of_study)

    return " ".join(parts)


def parse_record(raw: dict) -> CandidateRecord:
    """Parse one raw JSON dict into a CandidateRecord."""
    profile = raw.get("profile", {})

    record = CandidateRecord(
        candidate_id=raw["candidate_id"],
        name=profile.get("anonymized_name", ""),
        headline=profile.get("headline", ""),
        summary=profile.get("summary", ""),
        location=profile.get("location", ""),
        country=profile.get("country", ""),
        years_of_experience=float(profile.get("years_of_experience", 0)),
        current_title=profile.get("current_title", ""),
        current_company=profile.get("current_company", ""),
        current_company_size=profile.get("current_company_size", ""),
        current_industry=profile.get("current_industry", ""),
        career_history=[_parse_career(c) for c in raw.get("career_history", [])],
        education=[_parse_education(e) for e in raw.get("education", [])],
        skills=[_parse_skill(s) for s in raw.get("skills", [])],
        certifications=raw.get("certifications", []),
        languages=raw.get("languages", []),
        signals=_parse_signals(raw["redrob_signals"]) if "redrob_signals" in raw else None,
    )

    # Derived fields
    record.skill_names_lower = [s.name.lower() for s in record.skills]
    record.all_text = _build_all_text(record)

    return record


def stream_candidates(jsonl_path: str) -> Iterator[CandidateRecord]:
    """
    Stream candidates from a .jsonl or .jsonl.gz file.
    Yields one CandidateRecord at a time — memory-safe for 100K records.
    Skips malformed lines with a warning instead of crashing.
    """
    path = Path(jsonl_path)

    opener = gzip.open if path.suffix == ".gz" else open
    mode = "rt" if path.suffix == ".gz" else "r"

    with opener(path, mode, encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                raw = json.loads(line)
                yield parse_record(raw)
            except (json.JSONDecodeError, KeyError) as e:
                print(f"[WARN] Line {line_num}: skipped — {e}")
                continue


def load_all(jsonl_path: str) -> list[CandidateRecord]:
    """
    Load ALL candidates into memory. Only use when RAM allows (~8GB for 100K).
    Preferred path for the ranker since we need repeated passes.
    """
    return list(stream_candidates(jsonl_path))


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "candidates.jsonl"
    count = 0
    for rec in stream_candidates(path):
        count += 1
        if count == 1:
            print(f"First record: {rec.candidate_id} — {rec.name} — {rec.current_title}")
            print(f"  Skills: {[s.name for s in rec.skills[:5]]}")
            print(f"  YoE: {rec.years_of_experience}")
    print(f"\nTotal candidates: {count}")
