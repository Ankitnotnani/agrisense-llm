<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=180&section=header&text=AgriSense-LLM&fontSize=42&fontColor=fff&animation=twinkling&fontAlignY=32&desc=Explainable%20crop%20advisories%20for%20Indian%20farmers%20%7C%20RAG%20%2B%20QLoRA&descAlignY=55&descSize=16"/>

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&pause=1200&color=58A6FF&center=true&vCenter=true&width=800&lines=AgriSense-LLM;Explainable%2Bcrop%2Badvisories%2Bfor%2Bfarmers;RAG%2B%252B%2BQLoRA%2B%252B%2BFastAPI%2B%252B%2BReact;UPES%2BDehradun%2BMajor%2BProject" alt="Typing SVG" />

<br/>

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/ankit-notnani-24b11823a)
[![Gmail](https://img.shields.io/badge/Gmail-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:ankitnotnani6497@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Ankitnotnani/agrisense-llm)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-00C853?style=for-the-badge&logo=vercel&logoColor=white)](https://agrisense-llm.vercel.app)

</div>

---

## 1. Live URLs

| What | URL | Notes |
|---|---|---|
| Web app (frontend) | https://agrisense-llm.vercel.app | Vercel. Login with any name + 10-digit number (no real account) |
| API (backend) | https://agrisense-llm.onrender.com | Render free tier, the first request after idle can take about 60 s |
| API health | https://agrisense-llm.onrender.com/health | Returns provider and RAG status |
| Source code | https://github.com/Ankitnotnani/agrisense-llm | This repo |

---

## About the Project

**AgriSense-LLM** gives farmers a structured, explainable crop advisory instead of a free-form chatbot answer. A farmer picks crop, state and farm conditions, asks a question in English or Hindi, and gets six parts back: **Recommendation, Explanation, Evidence, Confidence, Next Action, Safety Note**.

Answers are grounded in a small source-attributed agricultural knowledge base (RAG), and a safety layer strips dosage numbers and checks grounding before the answer is shown.

Built as a major project at **UPES Dehradun (AIML)**. Mentor: **Mr. Aryan Gupta**.

<div align="center">

## Screenshots

<img src="docs/screenshots/landing.svg" alt="AgriSense-LLM landing page" width="85%"/>

<br/><br/>

<img src="docs/screenshots/dashboard.svg" alt="AgriSense-LLM advisory dashboard" width="85%"/>

<br/><br/>

<img src="docs/screenshots/advisory.svg" alt="AgriSense-LLM advisory result with evidence" width="85%"/>

<sub>Screenshots taken from the live hosted demo (wheat, Punjab, model M3).</sub>

</div>

---

## Features

- Six-part advisory: Recommendation, Explanation, Evidence, Confidence, Next Action, Safety Note
- Bilingual interface (English / Hindi) with advisories in the chosen language
- Voice input through browser speech recognition (hi-IN / en-IN, Chrome or Edge)
- Farm profile form: crop, state, soil, growth stage, weather, irrigation
- **M1 to M4 selector** to compare four configurations: base model, base + RAG, fine-tuned, fine-tuned + RAG
- Retrieval over a 12-document knowledge base with FAISS, shown as evidence cards with relevance scores
- Safety and grounding layer (`backend/app/safety.py`) that strips dosage numbers and checks grounding
- Animated scroll-story landing page and login page

---

## Tech Stack

**Backend and AI**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-0467DF?style=for-the-badge&logo=meta&logoColor=white)
![Hugging Face](https://img.shields.io/badge/Hugging%20Face-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)

**Frontend**

![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)

**Hosting**

![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logoColor=white)

| Layer | What is used |
|---|---|
| Model providers | Ollama (Llama 3.1 8B, local), Groq (hosted demo, `openai/gpt-oss-20b`), Hugging Face + LoRA adapter (needs a GPU), mock (offline UI tests only) |
| Retrieval | FastEmbed embeddings + FAISS index over `rag_kb/` |
| API | FastAPI with `/health`, `/health/deep` and `POST /advisory` |
| Fine-tuning | QLoRA notebook and script in `training/` |

---

## Architecture

```
Farmer (EN / Hindi, text or voice)
        |
   React + Vite app (Vercel)
        |  POST /advisory
   FastAPI backend (Render)
        |-- farm context rendering + missing-field check
        |-- RAG retrieval (FastEmbed + FAISS, 12 source docs)
        |-- prompt builder
        |-- model provider (Groq / Ollama / HF adapter)
        |-- safety + grounding layer
        v
   Six-part JSON advisory + evidence cards
```

---

## Repo Layout

| Folder | What it does | Status |
|---|---|---|
| `dataset/` | Generator for the derived synthetic instruction dataset, with dedup, safety filter and 80/10/10 split | Working. A 2,000-record sample is in `dataset/sample/` (1,600 train, 200 val, 200 test) |
| `rag_kb/` | 12 source-attributed knowledge docs and the FAISS index builder | Working |
| `backend/` | FastAPI app: context, retrieval, prompting, providers, safety | Working |
| `frontend/` | React + Vite web app | Working |
| `training/` | QLoRA fine-tuning (Colab notebook + script) for Llama 3.1 8B | Ready to run on Colab |
| `evaluation/` | Four-config comparison harness (M1 to M4) and a 20-question eval set | Ready to run |

---

## Run Locally (Windows)

**Easy way:** double-click the `.bat` files.

1. `setup.bat` (one time: installs Python and frontend dependencies)
2. `start-backend.bat` (API on port 8000, leave it open)
3. `start-frontend.bat`, then open http://localhost:5173

Install [Ollama](https://ollama.com/download/windows) and run `ollama pull llama3.1:8b` (about 5 GB) first, plus [Node.js](https://nodejs.org) 18+. Without Ollama the backend runs in mock mode for UI testing only.

**By hand**

```bash
pip install -r requirements.txt
cd backend
uvicorn app.main:app --port 8000
# in a second terminal
cd frontend
npm install
npm run dev
```

Hosted deployment steps (Render + Vercel + Groq) are in [`DEPLOY.md`](DEPLOY.md).

---

## Fine-tuning

Open `training/AgriSense_QLoRA_Colab.ipynb` in Google Colab (free T4). One real run was done on a 640-record subset for 40 steps: training loss went from 1.5651 to 0.0793 and validation loss from 0.5036 to 0.0766. This is a short demo run, not a benchmark.

The fine-tuned adapter needs a GPU to serve, so the hosted demo runs the base model with RAG (M3).

## Evaluation

```bash
python evaluation/evaluate.py --provider ollama --adapter-path path/to/agrisense-adapter
```

Automatic metrics (JSON validity, dosage-leak rate, evidence presence, retrieval relevance) are computed by the script. Qualitative metrics (correctness, expert agreement, hallucination, groundedness, completeness, safety) are left blank on purpose, they need human or expert scoring.

---

## Team

| Name | Role |
|---|---|
| **Ankit Notnani** | Team member |
| Abhishree Panwar | Team member |
| Kshaunish Singh | Team member |
| Chaitanya Gaur | Team member |

Mentor: **Mr. Aryan Gupta**, UPES Dehradun.

---

## Honesty Notes

- The dataset is **derived synthetic instruction data** (template-based), not individually expert-validated records.
- The hosted demo uses the base model with RAG. Fine-tuned configurations (M2, M4) need a GPU and are not served online.
- The `mock` provider exists only for offline pipeline tests. It is never used for a demo or for evaluation numbers.
- No accuracy or expert-agreement numbers are claimed. Only the training and validation loss values above come from a real run.
- Advisories are decision support, not a replacement for an agronomist.

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=100&section=footer"/>

</div>
