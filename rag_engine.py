"""Local RAG engine using PyMuPDF, NumPy cosine/hybrid retrieval, and Ollama."""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import psutil
import pymupdf
import requests

OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
DEFAULT_LLM_MODEL = os.environ.get("LOCAL_LLM_MODEL", "qwen2.5:3b")
DEFAULT_EMBED_MODEL = os.environ.get("LOCAL_EMBED_MODEL", "nomic-embed-text")


@dataclass
class Chunk:
    chunk_id: int
    page_num: int
    text: str


@dataclass
class RetrievalHit:
    chunk_id: int
    page_num: int
    score: float
    text: str


def extract_pages(pdf_path: str | Path) -> list[tuple[int, str]]:
    """Extract (1-indexed page_num, cleaned_text) from a PDF."""
    doc = pymupdf.open(str(pdf_path))
    pages: list[tuple[int, str]] = []
    for idx, page in enumerate(doc, start=1):
        raw = page.get_text("text") or ""
        cleaned = re.sub(r"[ \t]+", " ", raw)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        if cleaned:
            pages.append((idx, cleaned))
    return pages


def chunk_pages(
    pages: list[tuple[int, str]],
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> list[Chunk]:
    """Split each page into overlapping character chunks while preserving page numbers."""
    chunks: list[Chunk] = []
    cid = 0
    step = max(1, chunk_size - chunk_overlap)
    for page_num, text in pages:
        if len(text) <= chunk_size:
            chunks.append(Chunk(chunk_id=cid, page_num=page_num, text=text))
            cid += 1
            continue
        start = 0
        while start < len(text):
            end = start + chunk_size
            piece = text[start:end].strip()
            if piece:
                chunks.append(Chunk(chunk_id=cid, page_num=page_num, text=piece))
                cid += 1
            if end >= len(text):
                break
            start += step
    return chunks


def get_embedding(text: str, model: str = DEFAULT_EMBED_MODEL) -> np.ndarray:
    """Get a single L2-normalized embedding vector from local Ollama."""
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/embeddings",
        json={"model": model, "prompt": text},
        timeout=60,
    )
    resp.raise_for_status()
    vec = np.array(resp.json()["embedding"], dtype=np.float32)
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def build_or_load_index(
    pdf_path: str | Path,
    cache_dir: str | Path = "data/cache",
    chunk_size: int = 800,
    chunk_overlap: int = 150,
    embed_model: str = DEFAULT_EMBED_MODEL,
) -> tuple[list[Chunk], np.ndarray]:
    """Build or load cached chunks and normalized embedding matrix."""
    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)
    stem = Path(pdf_path).stem
    safe_model = re.sub(r"[^a-zA-Z0-9_-]", "_", embed_model)
    meta_file = cache_path / f"{stem}_{safe_model}_c{chunk_size}_o{chunk_overlap}.json"
    vec_file = cache_path / f"{stem}_{safe_model}_c{chunk_size}_o{chunk_overlap}.npy"

    if meta_file.exists() and vec_file.exists():
        raw_chunks = json.loads(meta_file.read_text(encoding="utf-8"))
        chunks = [Chunk(**c) for c in raw_chunks]
        embeddings = np.load(vec_file)
        return chunks, embeddings

    pages = extract_pages(pdf_path)
    chunks = chunk_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    vectors = [get_embedding(c.text, model=embed_model) for c in chunks]
    embeddings = np.vstack(vectors).astype(np.float32)

    meta_file.write_text(
        json.dumps([asdict(c) for c in chunks], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    np.save(vec_file, embeddings)
    return chunks, embeddings


def _keyword_score(query: str, text: str) -> float:
    """Simple normalized token-overlap score for hybrid retrieval."""
    q_tokens = set(re.findall(r"[a-zA-Z0-9]{2,}", query.lower()))
    if not q_tokens:
        return 0.0
    t_tokens = set(re.findall(r"[a-zA-Z0-9]{2,}", text.lower()))
    return len(q_tokens & t_tokens) / len(q_tokens)


def retrieve(
    query: str,
    chunks: list[Chunk],
    embeddings: np.ndarray,
    top_k: int = 4,
    mode: Literal["vector", "hybrid"] = "vector",
    embed_model: str = DEFAULT_EMBED_MODEL,
) -> list[RetrievalHit]:
    """Retrieve top-k chunks using vector cosine similarity or hybrid (vector + keyword)."""
    q_vec = get_embedding(query, model=embed_model)
    vec_scores = embeddings @ q_vec

    if mode == "hybrid":
        kw_scores = np.array([_keyword_score(query, c.text) for c in chunks], dtype=np.float32)
        scores = 0.7 * vec_scores + 0.3 * kw_scores
    else:
        scores = vec_scores

    top_indices = np.argsort(scores)[::-1][:top_k]
    return [
        RetrievalHit(
            chunk_id=chunks[i].chunk_id,
            page_num=chunks[i].page_num,
            score=float(scores[i]),
            text=chunks[i].text,
        )
        for i in top_indices
    ]


def measure_memory_mb() -> dict[str, float]:
    """Measure current Python process RSS and Ollama processes RSS in MB."""
    proc_mb = psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)
    ollama_mb = 0.0
    for p in psutil.process_iter(["name", "memory_info"]):
        try:
            name = (p.info["name"] or "").lower()
            if "ollama" in name and p.info["memory_info"]:
                ollama_mb += p.info["memory_info"].rss / (1024 * 1024)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return {
        "python_mb": round(proc_mb, 1),
        "ollama_ram_mb": round(ollama_mb, 1),
        "total_ram_mb": round(proc_mb + ollama_mb, 1),
    }


def answer_question(
    query: str,
    chunks: list[Chunk],
    embeddings: np.ndarray,
    llm_model: str = DEFAULT_LLM_MODEL,
    embed_model: str = DEFAULT_EMBED_MODEL,
    top_k: int = 4,
    retrieval_mode: Literal["vector", "hybrid"] = "vector",
    temperature: float = 0.1,
) -> dict:
    """Run local RAG Q&A and return answer, page citations, latency, and memory stats."""
    t0 = time.perf_counter()
    hits = retrieve(
        query=query,
        chunks=chunks,
        embeddings=embeddings,
        top_k=top_k,
        mode=retrieval_mode,
        embed_model=embed_model,
    )

    context_blocks = [
        f"[Page {h.page_num} | score={h.score:.3f}]\n{h.text}" for h in hits
    ]
    context_str = "\n\n---\n\n".join(context_blocks)

    system_prompt = (
        "You are a strict, accurate academic syllabus assistant. "
        "Answer ONLY using the provided context passages. "
        "Always cite the exact page number(s) like (Page X) in your answer. "
        "If the answer is not explicitly present in the provided passages, respond with: "
        "'Not found in the provided document.' Do not guess or invent facts."
    )
    user_prompt = f"Context:\n{context_str}\n\nQuestion: {query}\nAnswer:"

    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": llm_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "options": {"temperature": temperature, "num_ctx": 4096},
        },
        timeout=120,
    )
    resp.raise_for_status()
    answer_text = resp.json()["message"]["content"].strip()
    elapsed = round(time.perf_counter() - t0, 2)
    mem = measure_memory_mb()

    return {
        "question": query,
        "answer": answer_text,
        "pages_used": sorted({h.page_num for h in hits}),
        "citations": [
            {
                "page": h.page_num,
                "score": round(h.score, 4),
                "passage": h.text,
            }
            for h in hits
        ],
        "response_time_s": elapsed,
        "memory": mem,
        "model": llm_model,
        "retrieval_mode": retrieval_mode,
    }
