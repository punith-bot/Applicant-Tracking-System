"""
scoring_engine.py
────────────────
7-layer hybrid scoring engine. Computes composite scores for all candidates
using configurable weights from config.yaml.

Layers:
  1. Skill Match    (0.35) — structured skill matching + TF-IDF semantic bonus
  2. Career Quality (0.25) — title relevance + company type + career narrative
  3. Experience Fit (0.15) — years of experience vs JD band
  4. Behavioral     (0.15) — engagement, availability, response signals
  5. Education      (0.05) — degree level + institution tier
  6. Location       (0.05) — India location + relocation willingness
"""

from __future__ import annotations
import datetime
import math
import re
from typing import Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from candidate_ingestion import CandidateRecord, CareerEntry, EducationEntry, RedrobSignals
from jd_parser import JDSchema


# ── TF-IDF scorer (fitted once on all candidate texts) ────────────────────────

class TfidfScorer:
    def __init__(self, max_features: int = 5000):
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words="english",
            lowercase=True,
            analyzer="word",
            ngram_range=(1, 2),
        )
        self._fitted = False

    def fit(self, all_texts: list[str]):
        self.vectorizer.fit(all_texts)
        self._fitted = True

    def similarity(self, jd_text: str, candidate_text: str) -> float:
        if not self._fitted:
            return 0.0
        vecs = self.vectorizer.transform([jd_text, candidate_text])
        dot = (vecs[0] @ vecs[1].T).toarray()[0, 0]
        norm = np.linalg.norm(vecs[0].toarray()) * np.linalg.norm(vecs[1].toarray())
        if norm == 0:
            return 0.0
        return float(dot / norm)


# ── Individual scoring functions ──────────────────────────────────────────────

def _combo_match(candidate_skills: set[str], jd: JDSchema, combo_skills: list[str]) -> bool:
    for target in combo_skills:
        if not any(jd.match_skill_to_list(cs, [target]) for cs in candidate_skills):
            return False
    return True


def _count_matched_must_have(record: CandidateRecord, jd: JDSchema) -> int:
    candidate_skills = set(record.skill_names_lower)
    return sum(
        1 for s in jd.must_have_skills
        if any(jd.match_skill_to_list(cs, [s]) for cs in candidate_skills)
    )


def score_skill_match(record: CandidateRecord, jd: JDSchema,
                      tfidf: Optional[TfidfScorer] = None,
                      jd_text: str = "") -> float:
    candidate_skills = set(record.skill_names_lower)

    must_have_total = len(jd.must_have_skills)
    matched = _count_matched_must_have(record, jd)
    must_score = matched / must_have_total if must_have_total > 0 else 0.0

    nice_have_total = len(jd.nice_to_have_skills)
    matched_nice_count = sum(
        1 for s in jd.nice_to_have_skills
        if any(jd.match_skill_to_list(cs, [s]) for cs in candidate_skills)
    )
    nice_score = matched_nice_count / nice_have_total if nice_have_total > 0 else 1.0

    structured = 0.80 * must_score + 0.20 * nice_score

    semantic_bonus = 0.0
    if tfidf is not None and jd_text:
        semantic_bonus = tfidf.similarity(jd_text, record.all_text) * 0.10

    return min(structured + semantic_bonus, 1.0)


def compute_skill_gate_multiplier(record: CandidateRecord, jd: JDSchema) -> float:
    matched = _count_matched_must_have(record, jd)
    return jd.skill_gate_thresholds.get(matched, 1.0)


def compute_combo_bonus(record: CandidateRecord, jd: JDSchema) -> float:
    candidate_skills = set(record.skill_names_lower)
    total = 0.0
    for combo in jd.skill_combos:
        if _combo_match(candidate_skills, jd, combo["skills"]):
            total += combo["bonus"]
    return total


def score_career_quality(record: CandidateRecord, jd: JDSchema) -> float:
    if not record.career_history:
        return 0.3

    title_matches = 0
    company_matches = 0
    total_jobs = len(record.career_history)

    for job in record.career_history:
        title_lower = job.title.lower()
        if any(kw in title_lower for kw in jd.positive_title_keywords):
            title_matches += 1
        if job.company_size in jd.product_company_sizes:
            company_matches += 1

    current_title_lower = record.current_title.lower()
    current_title_match = 1.0 if any(
        kw in current_title_lower for kw in jd.positive_title_keywords
    ) else 0.0

    title_ratio = title_matches / total_jobs if total_jobs > 0 else 0.0
    company_ratio = company_matches / total_jobs if total_jobs > 0 else 0.0

    score = 0.40 * current_title_match + 0.35 * title_ratio + 0.25 * company_ratio
    return min(score, 1.0)


def score_experience_fit(record: CandidateRecord, jd: JDSchema) -> float:
    yoe = record.years_of_experience
    if yoe == 0:
        return 0.0

    min_y = jd.min_years
    max_y = jd.max_years
    mid = (min_y + max_y) / 2.0
    half_range = (max_y - min_y) / 2.0 + 3.0

    distance = abs(yoe - mid)
    score = 1.0 - (distance / half_range)
    return max(0.0, min(score, 1.0))


def score_behavioral(record: CandidateRecord, jd: JDSchema) -> float:
    signals = record.signals
    if signals is None:
        return 0.5

    today = datetime.date.today()

    open_score = 1.0 if signals.open_to_work_flag else 0.3

    recency_score = 0.0
    if signals.last_active_date:
        try:
            last_active = datetime.date.fromisoformat(signals.last_active_date)
            days_since = (today - last_active).days
            cutoff = jd.behavioral_thresholds.get("recency_cutoff_days", 180)
            recency_score = max(0.0, 1.0 - (days_since / cutoff))
        except (ValueError, TypeError):
            recency_score = 0.3
    else:
        recency_score = 0.3

    response_rate = signals.recruiter_response_rate
    min_rate = jd.behavioral_thresholds.get("min_response_rate", 0.10)
    response_score = min(response_rate / 0.50, 1.0) if response_rate >= min_rate else 0.1

    interview_score = signals.interview_completion_rate

    notice_days = signals.notice_period_days
    ideal_notice = jd.behavioral_thresholds.get("ideal_notice_days", 30)
    max_notice = jd.behavioral_thresholds.get("max_notice_days", 90)
    if notice_days <= ideal_notice:
        notice_score = 1.0
    elif notice_days >= max_notice:
        notice_score = 0.1
    else:
        notice_score = 1.0 - (notice_days - ideal_notice) / (max_notice - ideal_notice)

    profile_score = signals.profile_completeness_score

    bw = jd.behavioral_weights
    score = (
        bw.get("open_to_work", 0.20) * open_score +
        bw.get("recency", 0.25) * recency_score +
        bw.get("response_rate", 0.20) * response_score +
        bw.get("interview_completion", 0.15) * interview_score +
        bw.get("notice_period", 0.10) * notice_score +
        bw.get("profile_completeness", 0.10) * profile_score
    )
    return min(score, 1.0)


def score_education(record: CandidateRecord, jd: JDSchema) -> float:
    if not record.education:
        return 0.2

    degree_scores = {
        "phd": 1.0, "doctorate": 1.0,
        "master": 0.85, "mba": 0.85, "mtech": 0.85, "ms": 0.85,
        "bachelor": 0.70, "btech": 0.70, "ba": 0.70, "bsc": 0.70,
        "diploma": 0.45,
        "high school": 0.20,
    }

    tier_scores = {
        "tier_1": 1.0,
        "tier_2": 0.80,
        "tier_3": 0.60,
        "tier_4": 0.40,
        "unknown": 0.50,
    }

    edu_scores = []
    for edu in record.education:
        deg_score = 0.0
        for key, val in degree_scores.items():
            if key in edu.degree.lower():
                deg_score = max(deg_score, val)
        if deg_score == 0.0:
            deg_score = 0.4
        tier_score = tier_scores.get(edu.tier, 0.5)
        edu_scores.append(0.60 * deg_score + 0.40 * tier_score)

    return max(edu_scores) if edu_scores else 0.2


def score_location(record: CandidateRecord, jd: JDSchema) -> float:
    in_india = "india" in record.country.lower()
    can_relocate = record.signals and record.signals.willing_to_relocate

    if in_india:
        location_lower = record.location.lower()
        if any(city in location_lower for city in jd.preferred_locations):
            return 1.0
        return 0.85

    if can_relocate:
        return 0.60

    return 0.20


# ── Composite scoring ─────────────────────────────────────────────────────────

ScoreBreakdown = dict[str, float]


def compute_composite_score(
    record: CandidateRecord,
    jd: JDSchema,
    tfidf: Optional[TfidfScorer] = None,
    jd_text: str = "",
    penalty_multiplier: float = 1.0,
) -> tuple[float, ScoreBreakdown]:
    sm = score_skill_match(record, jd, tfidf, jd_text)
    cq = score_career_quality(record, jd)
    ef = score_experience_fit(record, jd)
    bh = score_behavioral(record, jd)
    ed = score_education(record, jd)
    loc = score_location(record, jd)

    w = jd.weights
    base = (
        w.get("skill_match", 0.35) * sm +
        w.get("career_quality", 0.25) * cq +
        w.get("experience_fit", 0.15) * ef +
        w.get("behavioral", 0.15) * bh +
        w.get("education", 0.05) * ed +
        w.get("location_bonus", 0.05) * loc
    )

    penalty = base * penalty_multiplier
    gate = compute_skill_gate_multiplier(record, jd)
    combo = compute_combo_bonus(record, jd)
    final = penalty * gate + combo

    matched = _count_matched_must_have(record, jd)

    breakdown = {
        "skill_match": round(sm, 4),
        "career_quality": round(cq, 4),
        "experience_fit": round(ef, 4),
        "behavioral": round(bh, 4),
        "education": round(ed, 4),
        "location": round(loc, 4),
        "base_score": round(base, 4),
        "penalty_multiplier": round(penalty_multiplier, 4),
        "skill_gate": round(gate, 4),
        "combo_bonus": round(combo, 4),
        "matched_must": matched,
        "final_score": round(final, 4),
    }

    return final, breakdown


def build_jd_text(jd: JDSchema) -> str:
    parts = [jd.title]
    parts.extend([f"must have {s}" for s in jd.must_have_skills])
    parts.extend([f"nice to have {s}" for s in jd.nice_to_have_skills])
    parts.append(f"{jd.min_years} to {jd.max_years} years experience")
    parts.extend(jd.preferred_locations)
    parts.extend(jd.positive_title_keywords)
    return " ".join(parts)
