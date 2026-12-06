# Deploy AgriSense-LLM (optional - the local demo is enough for submission)

## Easiest: run locally (recommended for the demo/viva)

1. Double-click `setup.bat` once.
2. Install Ollama, run `ollama pull llama3.1:8b`.
3. Double-click `start-backend.bat`, then `start-frontend.bat`.
4. Open http://localhost:5173.

## Hosted version (public link)

### 1. Backend on Render (free)

1. Push this repo to GitHub.
2. On https://render.com: New > Web Service > pick the repo.
   - Root directory: `backend`
   - Build command: `pip install -r ../requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Environment variables:
   - `MODEL_PROVIDER=groq`
   - `GROQ_API_KEY=<free key from https://console.groq.com>`
   - `ALLOWED_ORIGINS=https://<your-vercel-app>.vercel.app`
   - `RAG_INDEX_DIR=../rag_kb/index` (the index ships in the repo)
4. Note the Render URL, e.g. `https://agrisense-api.onrender.com`.

Caveat: Render's free tier has 512 MB RAM. The embedding model download on first
request is ~90 MB and usually fits, but cold starts are slow (~50 s). If the free
tier struggles, keep the backend local with Ollama for the demo.

### 2. Frontend on Vercel (free)

1. On https://vercel.com: Add New > Project > import the same repo.
   - Root directory: `frontend`
   - Framework preset: Vite (auto-detected)
2. Environment variable: `VITE_API_URL=https://agrisense-api.onrender.com`
3. Deploy. Open the Vercel URL, log in, and the app talks to the Render backend.

### Notes

- Groq serves the real Llama 3.1 8B (model `llama-3.1-8b-instant`), matching the
  report's base model. The Groq provider path is written but was NOT live-tested
  in the build environment (no API key there) - test it once with your key before
  the demo. Ollama path IS tested end-to-end.
- M2/M4 (fine-tuned) still need the trained adapter from the Colab notebook and a
  GPU machine (`MODEL_PROVIDER=hf`, `HF_ADAPTER_PATH=...`); they stay disabled
  otherwise.

## RAG on free tier: ONNX embeddings (no torch)

The backend embeds queries with the ONNX build of all-MiniLM-L6-v2 via
`fastembed`, not PyTorch/sentence-transformers. Reason: sentence-transformers
pulls the full torch + CUDA wheels (~2.5 GB) and OOM-kills Render's free 512 MB
instance on the first RAG query. The ONNX vectors are identical (verified
against the prebuilt index), so retrieval quality is unchanged. First request
after a cold start also downloads the ~90 MB ONNX model once - expect the first
M1/M3 answer after idle to take up to ~1-2 minutes; later answers are fast.
