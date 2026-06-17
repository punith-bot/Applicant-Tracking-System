"""
Streamlit Sandbox App — Redrob Hackathon
Run with: streamlit run app.py
Accepts a small candidate sample (JSON/JSONL) and produces a ranked CSV.
"""

import streamlit as st
import json
import csv
import io
import sys
import os

# Add parent dir so we can import rank.py functions
sys.path.insert(0, os.path.dirname(__file__))
from rank import score_candidate, generate_reasoning, is_honeypot, count_must_have

st.set_page_config(page_title="Redrob Candidate Ranker", page_icon="🎯", layout="wide")

st.title("🎯 Redrob Candidate Ranker")
st.markdown("**Intelligent Candidate Discovery & Ranking** — Upload candidates and get a ranked CSV.")

st.markdown("---")

# File upload
uploaded = st.file_uploader("Upload candidates (JSON or JSONL)", type=["json", "jsonl"])

if uploaded is not None:
    content = uploaded.read().decode("utf-8")

    # Parse
    candidates = []
    if uploaded.name.endswith(".json"):
        candidates = json.loads(content)
        if isinstance(candidates, dict):
            candidates = [candidates]
    else:
        for line in content.strip().split("\n"):
            if line.strip():
                candidates.append(json.loads(line))

    st.success(f"Loaded **{len(candidates)}** candidates.")

    if st.button("🚀 Run Ranking", type="primary"):
        with st.spinner("Scoring candidates..."):
            scored = []
            honeypots = 0
            for cand in candidates:
                sc, cats, flag = score_candidate(cand)
                if flag == "HONEYPOT":
                    honeypots += 1
                    continue
                scored.append((sc, cand["candidate_id"], cats, cand))

            scored.sort(key=lambda x: (-x[0], x[1]))
            top = scored[:100]

        st.info(f"Filtered **{honeypots}** honeypots. Ranking **{len(top)}** candidates.")

        # Display results
        st.markdown("### 📊 Top Ranked Candidates")

        rows = []
        for rank, (sc, cid, cats, cand) in enumerate(top, 1):
            reasoning = generate_reasoning(cand, sc, rank, cats)
            profile = cand.get("profile", {})
            rows.append({
                "Rank": rank,
                "ID": cid,
                "Score": round(sc, 6),
                "Title": profile.get("current_title", ""),
                "Company": profile.get("current_company", ""),
                "YOE": profile.get("years_of_experience", 0),
                "Reasoning": reasoning,
            })

        st.dataframe(rows, use_container_width=True, height=500)

        # Generate downloadable CSV
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for r in rows:
            writer.writerow([r["ID"], r["Rank"], r["Score"], r["Reasoning"]])

        st.download_button(
            label="📥 Download submission.csv",
            data=output.getvalue(),
            file_name="submission.csv",
            mime="text/csv",
        )

else:
    st.markdown("""
    ### How to use
    1. Upload a **JSON** or **JSONL** file containing candidate profiles
    2. Click **Run Ranking**
    3. Download the resulting `submission.csv`

    You can use `sample_candidates.json` (50 candidates) from the hackathon bundle to test.
    """)
