"""
output_formatter.py
───────────────────
Writes ranked candidates to:
  1. CSV  — submission.csv  (per competition spec: candidate_id, rank, score, reasoning)
  2. JSON — report.json     (full debug output with score breakdowns)
"""

from __future__ import annotations
import csv
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from candidate_ingestion import CandidateRecord
from jd_parser import JDSchema
from scoring_engine import ScoreBreakdown


@dataclass
class RankedCandidate:
    candidate_id: str
    rank: int
    final_score: float
    score_breakdown: ScoreBreakdown
    reasoning: str
    is_honeypot: bool
    honeypot_reasons: list[str]


def write_csv(ranked: list[RankedCandidate], output_dir: str = "output",
              out_path: Optional[str] = None):
    os.makedirs(output_dir, exist_ok=True)
    path = Path(out_path) if out_path else Path(output_dir) / "submission.csv"

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for c in ranked:
            writer.writerow([c.candidate_id, c.rank, f"{c.final_score:.4f}", c.reasoning])

    print(f"[OK] Submission CSV written: {path} ({len(ranked)} candidates)")
    return str(path)


def write_json(ranked: list[RankedCandidate], all_candidates: list[RankedCandidate],
               jd: JDSchema, output_dir: str = "output"):
    os.makedirs(output_dir, exist_ok=True)
    path = Path(output_dir) / "report.json"

    report = {
        "jd_summary": {
            "title": jd.title,
            "min_years": jd.min_years,
            "max_years": jd.max_years,
            "must_have_skills": jd.must_have_skills,
            "nice_to_have_skills_count": len(jd.nice_to_have_skills),
        },
        "top_candidates": [
            {
                "candidate_id": c.candidate_id,
                "rank": c.rank,
                "final_score": c.final_score,
                "score_breakdown": c.score_breakdown,
                "reasoning": c.reasoning,
            }
            for c in ranked
        ],
        "statistics": {
            "total_candidates_scored": len(all_candidates),
            "score_range": {
                "min": min(c.final_score for c in all_candidates),
                "max": max(c.final_score for c in all_candidates),
            },
            "honeypots_detected": sum(1 for c in all_candidates if c.is_honeypot),
        },
    }

    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"[OK] JSON report written: {path}")
    return str(path)


def write_top150_inspection(ranked: list[RankedCandidate], output_dir: str = "output"):
    os.makedirs(output_dir, exist_ok=True)
    path = Path(output_dir) / "top150_inspection.csv"

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "rank", "candidate_id", "final_score", "base_score",
            "skill_match", "career_quality", "experience_fit",
            "behavioral", "education", "location",
            "penalty_multiplier", "skill_gate", "combo_bonus",
            "matched_must", "reasoning"
        ])
        for c in ranked:
            sb = c.score_breakdown
            writer.writerow([
                c.rank, c.candidate_id, f"{c.final_score:.4f}",
                f"{sb.get('base_score', 0):.4f}",
                f"{sb.get('skill_match', 0):.4f}",
                f"{sb.get('career_quality', 0):.4f}",
                f"{sb.get('experience_fit', 0):.4f}",
                f"{sb.get('behavioral', 0):.4f}",
                f"{sb.get('education', 0):.4f}",
                f"{sb.get('location', 0):.4f}",
                f"{sb.get('penalty_multiplier', 1):.4f}",
                f"{sb.get('skill_gate', 1):.4f}",
                f"{sb.get('combo_bonus', 0):.4f}",
                sb.get('matched_must', 0),
                c.reasoning,
            ])

    print(f"[OK] Top 150 inspection CSV written: {path}")
    return str(path)


def write_all(ranked: list[RankedCandidate], all_candidates: list[RankedCandidate],
              jd: JDSchema, output_dir: str = "output",
              out_path: Optional[str] = None) -> tuple[str, str]:
    csv_path = write_csv(ranked, output_dir, out_path)
    json_path = write_json(ranked, all_candidates, jd, output_dir)
    return csv_path, json_path
