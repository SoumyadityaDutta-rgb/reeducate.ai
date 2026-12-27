"""CLI entry point for the local syllabus Q&A assistant."""

import argparse
from rag_engine import DEFAULT_LLM_MODEL, answer_question, build_or_load_index


def main() -> None:
    parser = argparse.ArgumentParser(description="Local On-Device Syllabus Q&A")
    parser.add_argument("question", help="Question to ask the document")
    parser.add_argument("--pdf", default="data/dbatu.pdf", help="Path to PDF")
    parser.add_argument("--model", default=DEFAULT_LLM_MODEL, help="Ollama model (<4B)")
    parser.add_argument("--mode", choices=["vector", "hybrid"], default="hybrid")
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args()

    chunks, embeddings = build_or_load_index(args.pdf)
    result = answer_question(
        query=args.question,
        chunks=chunks,
        embeddings=embeddings,
        llm_model=args.model,
        top_k=args.top_k,
        retrieval_mode=args.mode,
    )

    print(f"\nAnswer ({result['response_time_s']}s | RAM: {result['memory']['total_ram_mb']} MB):")
    print(result["answer"])
    print("\nPages cited:", result["pages_used"])
    for i, c in enumerate(result["citations"], 1):
        snippet = c["passage"].replace("\n", " ")[:180]
        print(f"  [{i}] Page {c['page']} (score={c['score']}): {snippet}...")


if __name__ == "__main__":
    main()
