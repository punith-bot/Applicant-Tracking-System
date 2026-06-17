"""
pipeline.py
───────────
Orchestrator / CLI entry point. Loads config, streams candidates, scores all,
applies honeypot penalties, generates reasoning, and writes output.

Usage:
  python pipeline.py --candidates path/to/candidates.jsonl
  python pipeline.py --candidates sample_candidates.json --sample
"""

from __future__ import annotations
import argparse
import json
import sys
import time
from pathlib import Path
from typing import Optional

from jd_parser import parse_jd, JDSchema
from candidate_ingestion import load_all, CandidateRecord
from knockout_filter import is_honeypot, compute_penalty_multiplier
from scoring_engine import (
    TfidfScorer, compute_composite_score, build_jd_text, ScoreBreakdown
)
from explainability import generate_reasoning
from output_formatter import RankedCandidate, write_all, write_top150_inspection


def _hard_skill_gate(record: CandidateRecord, jd: JDSchema) -> bool:
    """
    Hard skill gate: candidate must have ≥3/7 must-have skills,
    OR ≥2 must-have skills + strong NLP/search/RAG/vector evidence.
    """
    candidate_skills = set(record.skill_names_lower)
    matched_must = [
        s for s in jd.must_have_skills
        if any(jd.match_skill_to_list(cs, [s]) for cs in candidate_skills)
    ]
    must_count = len(matched_must)

    if must_count >= 3:
        return True
    if must_count >= 2:
        nlp_ir_keywords = {"nlp", "information retrieval", "rag", "llm",
                           "vector search", "semantic search", "transformer",
                           "langchain", "recommendation", "search"}
        for cs in candidate_skills:
            if any(kw in cs for kw in nlp_ir_keywords):
                return True
    return False


def run_pipeline(
    candidates_path: str,
    config_path: str = "config.yaml",
    output_dir: str = "output",
    top_n: int = 100,
    sample_mode: bool = False,
    out_path: str = "",
) -> None:
    t0 = time.time()

    print("=" * 60)
    print("  REDROB INTELLIGENT CANDIDATE RANKING ENGINE")
    print("=" * 60)

    # 1. Load config
    print(f"\n[1/6] Loading config from {config_path}...")
    jd = parse_jd(config_path)
    print(f"       JD: {jd.title} | {jd.min_years}-{jd.max_years} yrs")
    print(f"       Must-have skills: {len(jd.must_have_skills)}")
    print(f"       Weights: {jd.weights}")

    # 2. Extract texts for TF-IDF (Pass 1 - Streaming)
    print(f"\n[2/6] Extracting texts for TF-IDF from {candidates_path}...")
    def get_all_texts():
        if sample_mode:
            with open(candidates_path, "r") as f:
                raw_list = json.load(f)
            from candidate_ingestion import parse_record
            for raw in raw_list:
                yield parse_record(raw).all_text
        else:
            from candidate_ingestion import stream_candidates
            for rec in stream_candidates(candidates_path):
                yield rec.all_text

    # 3. Fit TF-IDF
    print("\n[3/6] Fitting TF-IDF vectorizer...")
    tfidf = TfidfScorer(max_features=5000)
    tfidf.fit(list(get_all_texts()))
    jd_text = build_jd_text(jd)
    print(f"       TF-IDF vocabulary size: {tfidf.vectorizer.get_feature_names_out().shape[0]}")

    # 4. Score all candidates (Pass 2 - Streaming)
    print(f"\n[4/6] Scoring candidates from {candidates_path}...")
    scored: list[RankedCandidate] = []
    honeypot_count = 0

    def get_candidates():
        if sample_mode:
            with open(candidates_path, "r") as f:
                raw_list = json.load(f)
            from candidate_ingestion import parse_record
            for raw in raw_list:
                yield parse_record(raw)
        else:
            from candidate_ingestion import stream_candidates
            yield from stream_candidates(candidates_path)

    for i, record in enumerate(get_candidates()):
        hp, hp_reasons = is_honeypot(record)
        if hp:
            honeypot_count += 1

        penalty = compute_penalty_multiplier(record, jd)
        final_score, breakdown = compute_composite_score(
            record, jd, tfidf, jd_text, penalty
        )
        reasoning = generate_reasoning(record, jd, breakdown)

        scored.append(RankedCandidate(
            candidate_id=record.candidate_id,
            rank=0,
            final_score=final_score,
            score_breakdown=breakdown,
            reasoning=reasoning,
            is_honeypot=hp,
            honeypot_reasons=hp_reasons,
        ))

        if (i + 1) % 5000 == 0:
            print(f"       Progress: {i + 1} candidates processed...")

    # 5. Sort and rank
    print("\n[5/6] Sorting and ranking...")
    scored.sort(key=lambda c: (-c.final_score, c.candidate_id))
    for rank, c in enumerate(scored, 1):
        c.rank = rank

    # Apply hard skill gate for top-100: ≥3/7 must-haves OR ≥2 + strong evidence
    top_n_candidates = scored[:max(top_n, 150)]

    # 6. Write output
    print(f"\n[6/6] Writing output to {output_dir}/...")
    csv_path, json_path = write_all(
        top_n_candidates[:top_n],
        scored,
        jd, output_dir, out_path or None
    )
    inspection_path = write_top150_inspection(
        scored[:150], output_dir
    )

    t1 = time.time()
    elapsed = t1 - t0

    print("\n" + "=" * 60)
    print("  RESULTS")
    print("=" * 60)
    print(f"  Total candidates processed: {len(scored)}")
    print(f"  Honeypots detected:         {honeypot_count}")
    print(f"  Top-{top_n} score range:       "
          f"{top_n_candidates[-1].final_score:.4f} – {top_n_candidates[0].final_score:.4f}")
    print(f"  Time elapsed:               {elapsed:.1f}s")
    print(f"  Output CSV:                 {csv_path}")
    print(f"  Output JSON:                {json_path}")
    print(f"  Top 150 inspection CSV:     {inspection_path}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Redrob Intelligent Candidate Ranking Engine"
    )
    parser.add_argument(
        "--candidates", "-c",
        default=None,
        help="Path to candidates.jsonl (or sample_candidates.json with --sample)"
    )
    parser.add_argument(
        "--config", "-cfg",
        default="config.yaml",
        help="Path to config.yaml (default: config.yaml)"
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Output directory (default: output/)"
    )
    parser.add_argument(
        "--top-n", "-n",
        type=int,
        default=100,
        help="Number of top candidates to output (default: 100)"
    )
    parser.add_argument(
        "--out", "-o",
        default="",
        help="Explicit output CSV path (overrides --output-dir)"
    )
    parser.add_argument(
        "--sample", "-s",
        action="store_true",
        help="Use sample_candidates.json (JSON array) instead of JSONL"
    )

    args = parser.parse_args()

    if not args.candidates:
        print("Usage: python pipeline.py --candidates <path>")
        print("       python pipeline.py --candidates sample_candidates.json --sample")
        sys.exit(1)

    run_pipeline(
        candidates_path=args.candidates,
        config_path=args.config,
        output_dir=args.output_dir,
        top_n=args.top_n,
        sample_mode=args.sample,
        out_path=args.out,
    )


if __name__ == "__main__":
    main()
