# AgriSense-LLM

A fine-tuned (QLoRA) + retrieval-grounded (RAG) LLM that gives farmers
structured, explainable crop advisories: Recommendation, Explanation, Evidence,
Confidence, Next Action, Safety Note.

Team: Ankit Notnani, Abhishree Panwar, Kshaunish Singh, Chaitanya Gaur.
Mentor: Mr. Aryan Gupta. UPES Dehradun, AIML.

## What is in this repo

| Folder | What it does | Status |
|---|---|---|
| `dataset/` | Generates the derived synthetic instruction dataset (25 crops x 20 states x 10 soils x 10 stages x 5 weather x 5 irrigation x 10 intents), with dedup, safety filter and 80/10/10 split | Working, verified (2K sample in `dataset/sample/`) |
| `rag_kb/` | Curated agricultural knowledge base (12 source-attributed docs) + FAISS index builder | Working, verified |
| `backend/` | FastAPI: farm context, RAG retrieval, prompt building, Llama 3.1 8B via Ollama, safety/grounding layer, six-part JSON output | Working, verified end-to-end |
| `frontend/` | React + Vite web app: animated scroll-story landing page (canvas particle field, pinned word-reveal, count-up stats, 3D tilt cards), login page, dashboard with farm profile form, question composer, M1-M4 selector, six-part advisory cards with evidence. Bilingual UI (English / Hindi switch) with advisories in the chosen language, plus voice input (browser speech recognition, hi-IN / en-IN) | Working, verified with screenshots |
| `training/` | QLoRA fine-tuning (Colab notebook + script) for Llama 3.1 8B | Ready to run on Colab |
| `evaluation/` | Four-config comparison harness (M1-M4) + 20-question eval set | Ready to run |

## Quick start (Windows, ~15 minutes)

**Easiest way: double-click the .bat files**

1. `setup.bat` - one-time: installs Python + frontend dependencies
2. `start-backend.bat` - starts the API on port 8000 (leave open)
3. `start-frontend.bat` - starts the web app, then open http://localhost:5173

Before the first run, install Ollama from https://ollama.com/download/windows
and run `ollama pull llama3.1:8b` (about 5 GB), plus Node.js 18+ from
https://nodejs.org. Without Ollama the backend runs in mock mode for UI testing.

**Or run the commands yourself**

1. **Install Ollama** from https://ollama.com/download/windows, then in a terminal:
   `ollama pull llama3.1:8b`  (about 5 GB download)
2. **Python deps**: in the project folder run
   `pip install -r requirements.txt`
3. **Start the API**: from the `backend` folder run
   `uvicorn app.main:app --port 8000`
4. **Start the frontend** (React + Vite): from the `frontend` folder run
   `npm install` then `npm run dev`, and open http://localhost:5173
   (needs Node.js 18+ from https://nodejs.org; the dev server proxies API calls to the backend on port 8000)

The web app opens on an animated landing page: scroll through the story, then
press **Open the app**, login with any name + 10-digit mobile number, set the
farm profile, ask a question, pick M1-M4, and press **Get Advisory**. Use the EN / हिंदी switch (top right)
to flip the whole interface and the advisory language. The mic button in the question
box uses the browser's speech recognition (Chrome/Edge, hi-IN or en-IN); if the mic is
blocked or unsupported, type the question instead.

## Deploying to the internet (hosted demo)

See `DEPLOY.md` - step-by-step for Render (free backend + Groq's free
llama-3.1-8b-instant API key, no GPU needed) and Vercel (free frontend).


## Fine-tuning (Google Colab, free T4)

Open `training/AgriSense_QLoRA_Colab.ipynb` in Google Colab and follow the cells.
The trained adapter is saved to `agrisense-adapter/`. To run the fine-tuned model
locally, set `MODEL_PROVIDER=hf` and `HF_ADAPTER_PATH=path/to/agrisense-adapter`
(needs a GPU machine; the Ollama path above is the simple demo).

## Evaluation

`python evaluation/evaluate.py --provider ollama --adapter-path path/to/agrisense-adapter`

Automatic metrics (JSON validity, dosage-leak rate, evidence presence, retrieval
relevance) are computed. Qualitative metrics (correctness, expert agreement,
hallucination, groundedness, completeness, explanation quality, safety) are left
blank on purpose: they need human/expert scoring.

## Honesty notes

- The 500K dataset is **derived synthetic instruction data** (template-based),
  not individually expert-validated records. The report says this too; keep it.
- Do not paste training losses or evaluation numbers into the report until you
  have actually run `training/` and `evaluation/` and have the real outputs.
- The `mock` model provider exists only for offline pipeline tests. Never use it
  for a demo or for evaluation numbers.
