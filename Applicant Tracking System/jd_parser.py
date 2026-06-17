"""
jd_parser.py
────────────
Parses the Job Description into a normalized schema object consumed by
the scoring engine. Works entirely from config.yaml — no LLM API calls
needed at runtime (the JD requirements have been hand-parsed into config).

For future multi-JD use, swap the config section with an LLM extraction
call that writes the same output dict structure.
"""

from __future__ import annotations
import yaml
import re
from pathlib import Path
from typing import Any


def load_config(config_path: str = "config.yaml") -> dict:
    """Load and return the full config dict."""
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


class JDSchema:
    """
    Normalized job description object.
    All downstream modules consume this instead of raw config.
    """

    def __init__(self, cfg: dict):
        jd = cfg["jd"]

        self.title: str = jd["title"]
        self.min_years: float = float(jd["min_years"])
        self.max_years: float = float(jd["max_years"])

        # Normalize all skill sets to lowercase for matching
        self.must_have_skills: list[str] = [s.lower() for s in jd["must_have_skills"]]
        self.nice_to_have_skills: list[str] = [s.lower() for s in jd["nice_to_have_skills"]]

        # Build synonym map: alias → canonical (both lowercased)
        self.skill_synonyms: dict[str, str] = {
            k.lower(): v.lower()
            for k, v in jd.get("skill_synonyms", {}).items()
        }

        self.preferred_locations: list[str] = [
            loc.lower() for loc in jd.get("preferred_locations", [])
        ]
        self.preferred_country: str = jd.get("preferred_country", "India").lower()
        self.preferred_work_modes: list[str] = jd.get("preferred_work_modes", [])

        self.positive_title_keywords: list[str] = [
            kw.lower() for kw in jd.get("positive_title_keywords", [])
        ]
        self.consulting_companies: list[str] = [
            c.lower() for c in jd.get("consulting_companies", [])
        ]
        self.product_company_sizes: list[str] = jd.get("product_company_sizes", [])

        # Behavioral config
        self.behavioral_weights: dict[str, float] = cfg["behavioral_weights"]
        self.behavioral_thresholds: dict[str, Any] = cfg["behavioral_thresholds"]

        # Scoring weights
        self.weights: dict[str, float] = cfg["weights"]

        # Skill gate thresholds: count -> multiplier
        self.skill_gate_thresholds: dict[int, float] = {
            int(k): float(v)
            for k, v in cfg.get("skill_gate", {}).get("thresholds", {}).items()
        }

        # Combo bonuses
        self.skill_combos: list[dict] = [
            {
                "skills": [s.lower() for s in c["skills"]],
                "bonus": float(c["bonus"]),
            }
            for c in cfg.get("skill_combos", [])
        ]

    def normalize_skill(self, raw: str) -> str:
        """Lowercase + apply synonym map."""
        lowered = raw.lower().strip()
        return self.skill_synonyms.get(lowered, lowered)

    def match_skill_to_list(self, candidate_skill: str, skill_list: list[str]) -> bool:
        """
        Return True if candidate_skill matches any skill in skill_list.
        Uses: exact match, synonym normalization, and substring containment
        (e.g. 'FAISS index' contains 'faiss').
        """
        normalized = self.normalize_skill(candidate_skill)

        for target in skill_list:
            target_norm = self.normalize_skill(target)
            if normalized == target_norm:
                return True
            # substring match — e.g. "sentence transformers (huggingface)" ↔ "sentence transformers"
            if target_norm in normalized or normalized in target_norm:
                return True
        return False

    def summary(self) -> dict:
        """Human-readable summary of the parsed JD."""
        return {
            "title": self.title,
            "experience_range": f"{self.min_years}–{self.max_years} years",
            "must_have_skills_count": len(self.must_have_skills),
            "nice_to_have_skills_count": len(self.nice_to_have_skills),
            "preferred_locations": self.preferred_locations,
            "preferred_country": self.preferred_country,
        }


def parse_jd(config_path: str = "config.yaml") -> JDSchema:
    """Main entry point: load config and return a JDSchema object."""
    cfg = load_config(config_path)
    schema = JDSchema(cfg)
    return schema


if __name__ == "__main__":
    jd = parse_jd()
    import json
    print(json.dumps(jd.summary(), indent=2))
    print(f"\nMust-have skills ({len(jd.must_have_skills)}): {jd.must_have_skills}")
    print(f"Nice-to-have skills ({len(jd.nice_to_have_skills)}): {jd.nice_to_have_skills[:10]}...")
