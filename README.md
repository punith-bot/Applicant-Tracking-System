# REDROB AI · Intelligent Candidate Discovery Engine

![Dashboard Interface](https://img.shields.io/badge/Interface-Interactive_Dashboard-a78bfa?style=flat-square)
![Python](https://img.shields.io/badge/Backend-Python_3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Hackathon](https://img.shields.io/badge/Event-Redrob_Hackathon_2026-f0abfc?style=flat-square)

A **modular, explainable candidate ranking system** and **interactive dashboard** built for the Redrob India.Runs Data & AI Hackathon.

This engine processes 100,000 candidate profiles in under 40 seconds to identify the top 100 Senior AI Engineers. It uses a custom **6-layer scoring algorithm**, strict honeypot detection rules, and synergistic skill combo bonuses, while remaining 100% explainable.

---

## ✨ Features

- 🏎️ **Memory-Safe Streaming**: Processes massive datasets (500MB+) locally without crashing the browser or hitting RAM limits.
- 🧠 **6-Layer Hybrid Scoring**: Evaluates candidates across Skill Match, Career Quality, Experience Fit, Behavioral Signals, Education, and Location.
- 🛡️ **Honeypot Detection**: 9 intelligent rules filter out keyword stuffers, fake timelines, and synthetic profiles.
- 💡 **Explainable AI (XAI)**: Generates fact-based, natural language reasoning for every ranked candidate. No black boxes.
- 🎨 **Dark-Pastel Dashboard**: A stunning, interactive UI with particle physics, hover-lift architecture cards, and dynamic data ingestion.

---

## 🚀 Quick Start (Web Dashboard)

The easiest way to experience the engine is through the interactive web dashboard.

1. Navigate to the project root folder.
2. Start a local Python web server:
   ```bash
   python -m http.server 8000
   ```
3. Open your browser and go to `http://localhost:8000/index.html`.
4. Click **Start**, upload your `.jsonl` or `.csv` dataset, and hit **Launch Pipeline**!

---

## 💻 Quick Start (Python CLI)

If you prefer to run the core ranking engine from the terminal to generate the final `submission.csv`:

1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the pipeline on the full dataset:
   ```bash
   python pipeline.py --candidates candidates.jsonl --out submission.csv
   ```
3. Validate your output format:
   ```bash
   python validate_submission.py submission.csv
   ```

---

## 📊 Scoring Architecture

The backend pipeline orchestrates the following flow:

1. **Knockout Filter (Honeypot Detection)**: Eliminates candidates with impossible timelines or 0-month expert skills.
2. **Scoring Engine**:
   - **Skill Match (35%)**: TF-IDF semantic alignment + must-have skill extraction.
   - **Career Quality (25%)**: Title relevance, product company pedigree, ML career trajectory.
   - **Experience Fit (15%)**: Gaussian distance scoring centered on 5–9 years.
   - **Behavioral (15%)**: Notice period, response rate, open-to-work status.
   - **Education (5%)** & **Location (5%)**: Tiered scoring for degrees and geo-fit.
3. **Skill Gate Multiplier**: Multiplicative penalties for missing core requirements (e.g., Python, ML).
4. **Combo Bonuses**: Additive synergy bonuses for rare combinations (e.g., `vector_db` + `embeddings` + `python`).
5. **Explainability Module**: Generates a 280-character maximum reasoning string for the recruiter.

---

## 📁 Repository Structure

| File / Folder | Description |
|---------------|-------------|
| `index.html` / `styles.css` / `app.js` | The interactive frontend dashboard. |
| `pipeline.py` | The main Python CLI orchestrator for the backend. |
| `scoring_engine.py` | Contains the 6-layer scoring logic and TF-IDF vectorizer. |
| `knockout_filter.py` | Contains the 9 honeypot detection rules. |
| `explainability.py` | Generates the natural language reasoning text. |
| `candidate_ingestion.py` | Handles memory-safe streaming of large `.jsonl` files. |
| `config.yaml` | All tunable parameters, weights, and skill sets. |
| `submission_metadata.yaml` | Required team metadata for hackathon submission. |

---

*Built with ❤️ for the Redrob Intelligent Candidate Discovery Engine Hackathon.*
