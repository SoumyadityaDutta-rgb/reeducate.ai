"""Streamlit UI for the Local On-Device AI Syllabus Assistant."""

import streamlit as st
from rag_engine import (
    DEFAULT_EMBED_MODEL,
    DEFAULT_LLM_MODEL,
    answer_question,
    build_or_load_index,
)

PDF_PATH = "data/dbatu.pdf"

st.set_page_config(page_title="On-Device Syllabus AI", page_icon="🎓", layout="wide")

st.title("🎓 On-Device Campus AI Assistant")
st.caption(
    f"100% Local & Private | Model: `{DEFAULT_LLM_MODEL}` (<4B params via Ollama) | "
    f"Embeddings: `{DEFAULT_EMBED_MODEL}` | Document: DBATU B.Tech AI & DS Syllabus (45 pages)"
)

with st.sidebar:
    st.header("Settings")
    llm_model = st.text_input("Ollama LLM (<4B)", value=DEFAULT_LLM_MODEL)
    retrieval_mode = st.radio("Retrieval Mode", ["hybrid", "vector"], index=0)
    top_k = st.slider("Top-K Passages", min_value=2, max_value=8, value=4)
    chunk_size = st.selectbox("Chunk Size (chars)", [500, 800, 1200], index=1)
    st.markdown("---")
    st.markdown("**Sample Questions**")
    samples = [
        "What are the credits for Data Structures in the third semester?",
        "What are the 5 units covered in Artificial Intelligence (25AFAIPC304)?",
        "What is the examination scheme (CA, MSE, ESE) for Engineering Mathematics-III?",
        "What is the hostel fee per semester at DBATU?",
    ]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["prefill_q"] = s


@st.cache_resource(show_spinner="Indexing 45-page syllabus locally...")
def load_rag_index(pdf_path: str, c_size: int):
    return build_or_load_index(pdf_path, chunk_size=c_size, chunk_overlap=150)


chunks, embeddings = load_rag_index(PDF_PATH, chunk_size)

query = st.text_input(
    "Ask a question about the B.Tech AI & DS syllabus:",
    value=st.session_state.get("prefill_q", ""),
    placeholder="e.g., What are the course outcomes for Data Structures?",
)

if st.button("Ask Local AI", type="primary") and query.strip():
    with st.spinner("Running local inference on your GPU..."):
        res = answer_question(
            query=query.strip(),
            chunks=chunks,
            embeddings=embeddings,
            llm_model=llm_model,
            top_k=top_k,
            retrieval_mode=retrieval_mode,
        )

    col1, col2, col3 = st.columns(3)
    col1.metric("Response Time", f"{res['response_time_s']} s")
    col2.metric("Pages Cited", ", ".join(map(str, res["pages_used"])))
    col3.metric("Total RAM Used", f"{res['memory']['total_ram_mb']} MB")

    st.subheader("Answer")
    st.write(res["answer"])

    st.subheader("Passages Used (Ground Truth Citations)")
    for i, c in enumerate(res["citations"], 1):
        with st.expander(f"Passage {i} — Page {c['page']} (Similarity Score: {c['score']})"):
            st.text(c["passage"])
