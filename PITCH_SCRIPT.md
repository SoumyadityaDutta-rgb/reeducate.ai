# 3-Minute Demo Pitch Script (For a University VC or Enterprise CTO)

**Target Audience:** University Vice-Chancellor / Dean (Coding Pro) & Enterprise CTO / CIO (Planto.ai & Vani).

---

### [0:00 – 0:40] The Problem: Cloud AI Doesn't Fit Campus or Enterprise Data
"Imagine you're a university Dean with 20,000 students' academic records and proprietary curricula, or a CTO with internal SOPs and customer contracts. When you send that data to a cloud LLM, you hit three walls:
1. **Data Privacy & Compliance:** Student records and enterprise IP leave your network.
2. **Unpredictable Token Bills:** Scaling AI to every student or employee on a cloud API burns budget fast.
3. **Zero Grounding:** Generic models hallucinate policies and course rules."

### [0:40 – 1:30] The Solution: On-Device AI (<4B Params)
"What you're seeing right now is a **100% local AI assistant** running on a standard 6 GB laptop GPU—zero cloud calls, zero API keys, zero data leaving this machine.
We indexed a **45-page B.Tech AI & Data Science syllabus** locally using a 3-billion-parameter open-source model (`qwen2.5:3b`)."

*(Show live Streamlit UI in `app.py`)*
- Ask a syllabus question (e.g., *"What are the 5 units covered in Artificial Intelligence, and what is the exam scheme?"*)
- Point out:
  1. **Speed & Footprint:** Answers in ~2–4 seconds using under ~3 GB RAM/VRAM.
  2. **Exact Page Citations:** Every answer shows the exact page number and raw passage used—so a Dean or CTO can verify it in one click.
  3. **Honest Refusal:** Ask *"What is the hostel fee at DBATU?"* -> It replies *"Not found in the provided document"* instead of making up a number.

### [1:30 – 2:20] How We Measured & Improved It
"In enterprise and campus deployments, you can't ship vibes—you ship metrics. We tested 25 questions (10 easy, 10 hard, 5 unanswerable).
When we switched just **one** thing—from pure vector search to **hybrid retrieval (vector + keyword matching)**—our accuracy jumped on exact course codes and syllabus tables while keeping latency and memory flat."

*(Briefly show `outputs/evaluation_results.xlsx` Before/After summary)*

### [2:20 – 3:00] Why This Matters for Planto.ai (Vani) & Coding Pro
"This is the exact architecture behind **Planto.ai's on-device voice agent Vani** for enterprises, and **Coding Pro** for AI-enabled campuses:
- For **CTOs (Planto.ai / Vani):** Your employees get instant voice and document AI that never leaks company data and costs \$0 per token.
- For **University VCs & Deans (Coding Pro):** You can roll out an AI-native campus across 20,000+ students—starting with top private universities like VIT, SRM, Amrita, Manipal, and BITS—with verifiable citations and predictable infrastructure costs.

On-device AI isn't a compromise anymore—it's faster, private, and ready for production today."
