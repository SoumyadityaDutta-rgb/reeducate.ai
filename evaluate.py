"""Run 25-question evaluation and Before/After retrieval ablation."""

from __future__ import annotations

import json
import re
from pathlib import Path
from statistics import mean

import openpyxl
from openpyxl.styles import Font, PatternFill

from rag_engine import DEFAULT_LLM_MODEL, answer_question, build_or_load_index

PDF_PATH = "data/dbatu.pdf"
QUESTIONS_PATH = "eval_questions.json"
OUT_DIR = Path("outputs")


def score_response(q_item: dict, res: dict) -> dict:
    """Heuristically score accuracy, citation correctness, and hallucination."""
    ans_lower = res["answer"].lower()
    cat = q_item["category"]

    if cat == "unanswerable":
        refused = any(kw in ans_lower for kw in q_item["expected_keywords"])
        accurate = 1.0 if refused else 0.0
        hallucinated = 0 if refused else 1
        page_hit = True
    else:
        matched = sum(1 for kw in q_item["expected_keywords"] if kw.lower() in ans_lower)
        ratio = matched / len(q_item["expected_keywords"])
        accurate = 1.0 if ratio >= 0.7 else (0.5 if ratio >= 0.4 else 0.0)
        # Hallucination check: answerable question where model invented numbers/facts or failed completely
        hallucinated = 1 if (accurate == 0.0 and "not found" not in ans_lower) else 0
        expected_pages = set(q_item["expected_pages"])
        page_hit = bool(expected_pages & set(res["pages_used"]))

    return {
        "accuracy_score": accurate,
        "hallucinated": hallucinated,
        "page_hit": page_hit,
    }


def run_config(
    questions: list[dict],
    chunks,
    embeddings,
    retrieval_mode: str,
    label: str,
) -> tuple[list[dict], dict]:
    rows = []
    for q in questions:
        res = answer_question(
            query=q["question"],
            chunks=chunks,
            embeddings=embeddings,
            llm_model=DEFAULT_LLM_MODEL,
            top_k=4,
            retrieval_mode=retrieval_mode,  # type: ignore[arg-type]
        )
        sc = score_response(q, res)
        rows.append(
            {
                "config": label,
                "id": q["id"],
                "category": q["category"],
                "question": q["question"],
                "ground_truth": q["ground_truth"],
                "model_answer": res["answer"],
                "pages_cited": ", ".join(map(str, res["pages_used"])),
                "expected_pages": ", ".join(map(str, q["expected_pages"])),
                "page_hit": sc["page_hit"],
                "accuracy_score": sc["accuracy_score"],
                "hallucinated": sc["hallucinated"],
                "response_time_s": res["response_time_s"],
                "total_ram_mb": res["memory"]["total_ram_mb"],
            }
        )

    summary = {
        "config": label,
        "retrieval_mode": retrieval_mode,
        "total_questions": len(rows),
        "overall_accuracy_pct": round(mean(r["accuracy_score"] for r in rows) * 100, 1),
        "easy_accuracy_pct": round(
            mean(r["accuracy_score"] for r in rows if r["category"] == "easy") * 100, 1
        ),
        "hard_accuracy_pct": round(
            mean(r["accuracy_score"] for r in rows if r["category"] == "hard") * 100, 1
        ),
        "unanswerable_accuracy_pct": round(
            mean(r["accuracy_score"] for r in rows if r["category"] == "unanswerable") * 100, 1
        ),
        "avg_response_time_s": round(mean(r["response_time_s"] for r in rows), 2),
        "avg_ram_mb": round(mean(r["total_ram_mb"] for r in rows), 1),
        "hallucination_count": sum(r["hallucinated"] for r in rows),
        "hallucination_rate_pct": round(
            sum(r["hallucinated"] for r in rows) / len(rows) * 100, 1
        ),
        "citation_hit_rate_pct": round(
            sum(1 for r in rows if r["page_hit"]) / len(rows) * 100, 1
        ),
    }
    return rows, summary


def save_excel(
    before_summary: dict,
    after_summary: dict,
    before_rows: list[dict],
    after_rows: list[dict],
    out_path: Path,
) -> None:
    wb = openpyxl.Workbook()
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)

    # Sheet 1: Summary & Before/After
    ws1 = wb.active
    ws1.title = "Before_After_Summary"
    headers = list(before_summary.keys())
    ws1.append(headers)
    for col in range(1, len(headers) + 1):
        cell = ws1.cell(1, col)
        cell.fill = header_fill
        cell.font = header_font
    ws1.append(list(before_summary.values()))
    ws1.append(list(after_summary.values()))

    # Sheet 2 & 3: Detailed results
    for title, rows in [("After_Hybrid_Results", after_rows), ("Before_Vector_Results", before_rows)]:
        ws = wb.create_sheet(title)
        cols = list(rows[0].keys())
        ws.append(cols)
        for col in range(1, len(cols) + 1):
            cell = ws.cell(1, col)
            cell.fill = header_fill
            cell.font = header_font
        for r in rows:
            ws.append(list(r.values()))

    wb.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    questions = json.loads(Path(QUESTIONS_PATH).read_text(encoding="utf-8"))
    chunks, embeddings = build_or_load_index(PDF_PATH, chunk_size=800, chunk_overlap=150)

    print("Running BEFORE (vector-only retrieval)...")
    before_rows, before_summary = run_config(questions, chunks, embeddings, "vector", "Before (Vector)")

    print("Running AFTER (hybrid vector+keyword retrieval)...")
    after_rows, after_summary = run_config(questions, chunks, embeddings, "hybrid", "After (Hybrid)")

    xlsx_path = OUT_DIR / "evaluation_results.xlsx"
    save_excel(before_summary, after_summary, before_rows, after_rows, xlsx_path)

    report_json = OUT_DIR / "evaluation_summary.json"
    report_json.write_text(
        json.dumps(
            {
                "before": before_summary,
                "after": after_summary,
                "worst_failures_after": sorted(
                    after_rows, key=lambda x: (x["accuracy_score"], -x["hallucinated"])
                )[:3],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\n=== BEFORE / AFTER SUMMARY ===")
    for k in before_summary:
        print(f"{k:28s} | {str(before_summary[k]):18s} | {str(after_summary[k])}")
    print(f"\nSaved Excel sheet to {xlsx_path}")


if __name__ == "__main__":
    main()
