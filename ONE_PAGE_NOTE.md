# One-Page Note: Tools, Time Spent & Week-1 Plan

## 1. AI Tools Declared
- **Local Inference:** Ollama (`qwen2.5:3b` <4B LLM, `nomic-embed-text` 137M embeddings) running 100% locally on a 6 GB laptop GPU.
- **Coding & Research Assistant:** Antigravity (Gemini) used for scaffolding Python modules (`rag_engine.py`, `evaluate.py`, `score_universities.py`), structuring the evaluation rubric, and drafting documentation. Every line of code and scoring logic has been reviewed and can be explained live.

## 2. Time Spent (Breakdown)
- **Setup & Document Selection (1.5 hrs):** Evaluated public 40+ page Indian engineering curricula; selected the 45-page DBATU NEP-2020 B.Tech AI & DS syllabus.
- **Local RAG Build (2.5 hrs):** Built `rag_engine.py` (PyMuPDF + NumPy cosine/hybrid search + Ollama REST API), Streamlit UI (`app.py`), and CLI (`cli.py`) with page-level citations and memory/latency telemetry.
- **25-Question Evaluation & Ablation (2.0 hrs):** Authored 25 test questions (10 easy, 10 hard, 5 unanswerable), ran Before (`vector`) vs After (`hybrid`) retrieval experiments, and analyzed the 3 worst failures.
- **University Data Scoring (2.0 hrs):** Compiled public NIRF 2024, NAAC, AI/DS program, and incubator data for 25 private Indian universities; built `score_universities.py` and `university_scoring.xlsx`.
- **Pitch & Documentation (1.5 hrs):** Prepared README (<10 min setup), 3-minute VC/CTO demo script, and recorded demo + intro videos.

## 3. Week-1 Plan (If Selected)
- **Days 1–2 (Onboarding & Codebase Deep Dive):** Set up dev environment for **Planto.ai / Vani** (on-device voice agent) and **Coding Pro**; review current evaluation harnesses, latency budgets, and edge-model quantization targets.
- **Days 3–4 (Benchmarking & Failure Analysis):** Build an automated regression suite for Vani / Coding Pro campus queries (latency, RAM/VRAM footprint, hallucination rate on out-of-scope prompts, and hybrid retrieval for course/enterprise jargon).
- **Day 5 (First Shipped Improvement):** Ship a measurable improvement—either a hybrid/reranked retrieval layer or a tighter grounding prompt/quantization config—with a before/after evaluation report for the team.
