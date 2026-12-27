# Part B: 25-Question Evaluation & Before/After Ablation

- **Model:** `qwen2.5:3b` (3.09B parameters, < 4B limit, 1.9 GB quantized via local Ollama)
- **Embeddings:** `nomic-embed-text` (137M parameters, 274 MB via local Ollama)
- **Document:** [dbatu.pdf](file:///c:/Users/to_sa/Documents/soumyaprojects/reducate.ai/data/dbatu.pdf) (45 pages)
- **Benchmark:** 25 questions (10 Easy, 10 Hard, 5 Unanswerable) in [eval_questions.json](file:///c:/Users/to_sa/Documents/soumyaprojects/reducate.ai/eval_questions.json)
- **Single Variable Changed:** **Retrieval mode** (`vector` cosine similarity -> `hybrid` 70% vector + 30% keyword overlap), keeping `qwen2.5:3b`, `chunk_size=800`, `chunk_overlap=150`, and `top_k=4` identical.

## Before / After Results Table

| Metric | Before (`vector`) | After (`hybrid`) | Delta |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | **52.0%** | **76.0%** | **+24.0%** |
| Easy Question Accuracy (10 Qs) | 40.0% | 60.0% | +20.0% |
| Hard Question Accuracy (10 Qs) | 40.0% | 80.0% | +40.0% |
| Unanswerable Refusal Accuracy (5 Qs) | 100.0% | 100.0% | 0.0% |
| **Citation Hit Rate (Exact Page)** | 88.0% | **100.0%** | **+12.0%** |
| Avg Response Time | 4.33 s | 1.34 s | -2.99 s |
| Avg Process RAM (Python + Ollama RSS) | 118.4 MB | 100.4 MB | -18.0 MB |
| **Hallucination Rate** | 20.0% (5/25) | **16.0% (4/25)** | **-4.0%** |

*(Note: Ollama also loads `qwen2.5:3b` (1.9 GB) + `nomic-embed-text` (274 MB) into the 6 GB GPU VRAM; full per-question answers and scores are in [evaluation_results.xlsx](file:///c:/Users/to_sa/Documents/soumyaprojects/reducate.ai/outputs/evaluation_results.xlsx).)*

## 3 Worst Failures (After Hybrid) & What We'd Fix Next

1. **E04 — "How many total credits are there in the Third Semester?"**
   - **Expected:** `23` (Page 2) | **Model Answered:** `12` (hallucinated partial sum).
   - **Root Cause:** Fixed `chunk_size=800` split the Semester III curriculum table on Page 2 before the `Total ... 23` row at the bottom.
   - **Next Fix:** Use **table-aware / page-level chunking** for summary curriculum tables so the `Total` row stays in the same chunk as the semester header.

2. **E06 — "What are the total credits in the Fourth Semester?"**
   - **Expected:** `17` (Page 3) | **Model Answered:** `18` (hallucinated partial sum).
   - **Root Cause:** Same table-splitting issue on Page 3; the `Total ... 17` row fell into the second chunk of Page 3, and the 3B model mis-summed the visible subset.
   - **Next Fix:** Keep whole tables intact as Markdown tables (`pymupdf4llm`) during ingestion.

3. **E10 — "What is the course code for Prompt Engineering in Semester III?"**
   - **Expected:** `25AFAIPC307` (Page 2) | **Model Answered:** `PCC1`.
   - **Root Cause:** Plain-text PDF extraction linearized multi-column table cells, causing `qwen2.5:3b` to confuse the `Course Category` column with `Course Code`, and the bottom half of Page 2 wasn't retrieved.
   - **Next Fix:** Convert PDF tables to structured Markdown (`| Category | Code | Course Name | Credits |`) so column headers stay explicitly aligned with cell values.
