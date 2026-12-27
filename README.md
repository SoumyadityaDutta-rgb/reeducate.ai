# On-Device Campus AI Assistant (Local RAG < 4B)

A 100% local, privacy-preserving document Q&A assistant running **under 4 billion parameters** on a consumer laptop GPU (6 GB VRAM) using **Ollama**, **PyMuPDF**, **NumPy**, and **Streamlit**—with zero paid APIs or cloud model calls.

## Document Indexed
- **Source:** Dr. Babasaheb Ambedkar Technological University (DBATU) — *B.Tech (Artificial Intelligence and Data Science / AI & ML and Allied) Syllabus Aligned with NEP 2020 (Effective 2025–2026)*
- **Length:** 45 pages (`data/dbatu.pdf`)
- **Ground-Truth Citations:** Every answer displays the exact page number(s) and retrieved text passages used.

## Quick Start (Under 10 Minutes)

### 1. Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) installed and running

### 2. Pull the Local Open-Source Models (< 4B)
```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```
- `qwen2.5:3b`: 3.09B parameters (~1.9 GB quantized), runs fast on 6 GB VRAM.
- `nomic-embed-text`: 137M parameters (~274 MB), local embeddings.

### 3. Install Python Dependencies
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the Assistant
**Web UI (Streamlit):**
```powershell
streamlit run app.py
```

**CLI:**
```powershell
python cli.py "What are the credits for Data Structures in the third semester?"
```

### 5. Reproduce Evaluation & University Ranking
```powershell
python evaluate.py
python score_universities.py
```
Outputs are saved to `outputs/evaluation_results.xlsx` and `outputs/university_scoring.xlsx`.

## Project Structure
- `rag_engine.py` — PDF extraction, overlapping chunking, local Ollama embeddings, vector & hybrid retrieval, memory/latency telemetry.
- `app.py` — Streamlit UI with live citations, response time, and RAM metrics.
- `cli.py` — Terminal Q&A interface.
- `eval_questions.json` — 25-question benchmark (10 easy, 10 hard, 5 unanswerable).
- `evaluate.py` — Automated Before/After ablation runner (`vector` vs `hybrid` retrieval) + Excel exporter.
- `score_universities.py` — Public-data scoring model for 25 private Indian universities.
- `ONE_PAGE_NOTE.md` — Tools declared, time spent, and Week-1 plan.
- `PITCH_SCRIPT.md` — 3-minute VC / CTO demo pitch script.
