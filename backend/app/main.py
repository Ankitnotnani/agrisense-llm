"""AgriSense-LLM FastAPI application.

Run from backend/:
    uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .context import missing_fields, render_context
from .prompting import build_prompt, parse_model_output
from .providers import get_provider
from .safety import grounding_check, strip_dosages
from .schemas import AdvisoryRequest, AdvisoryResponse, HealthResponse

app = FastAPI(title="AgriSense-LLM API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"] + config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_provider = None


def provider():
    global _provider
    if _provider is None:
        _provider = get_provider()
    return _provider


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        provider=config.MODEL_PROVIDER,
        rag_enabled=config.RAG_ENABLED,
        finetuned_adapter=bool(config.HF_ADAPTER_PATH),
    )


@app.post("/advisory", response_model=AdvisoryResponse)
def advisory(req: AdvisoryRequest):
    from .rag import retrieve  # deferred so non-RAG configs don't need the index

    rag_on = config.RAG_ENABLED if req.rag_enabled is None else req.rag_enabled
    evidence = []
    if rag_on:
        try:
            q = f"{req.context.crop} {req.context.state} {req.question}"
            evidence = retrieve(q, config.RAG_INDEX_DIR, config.RAG_TOP_K)
        except FileNotFoundError as e:
            raise HTTPException(status_code=503, detail=str(e))

    prompt = build_prompt(render_context(req.context), req.question, evidence,
                          language=req.language)
    raw = provider().generate(prompt)
    parsed = parse_model_output(raw)

    fallback_used = False
    if parsed is None:
        fallback_used = True
        parsed = {
            "recommendation": ("I could not produce a reliable structured answer for this "
                               "question just now."),
            "explanation": ("The model output did not meet the required structured format, "
                            "so the system is declining to guess."),
            "confidence": "Low",
            "next_action": ("Please consult your local Krishi Vigyan Kendra (KVK) or "
                            "agricultural extension officer with your crop details."),
            "safety_note": "General guidance only; do not act on unverified advice.",
        }

    missing = missing_fields(req.context)
    if missing and parsed["confidence"] == "High":
        parsed["confidence"] = "Moderate"

    parsed = grounding_check(parsed, evidence)

    cleaned = {}
    for k in ("recommendation", "explanation", "next_action", "safety_note"):
        txt, _ = strip_dosages(parsed[k])
        cleaned[k] = txt

    finetuned = bool(config.HF_ADAPTER_PATH)
    if not finetuned and not rag_on:
        label = "M1 - Base Llama (no RAG)"
    elif finetuned and not rag_on:
        label = "M2 - Fine-tuned Llama (no RAG)"
    elif not finetuned and rag_on:
        label = "M3 - Base Llama + RAG"
    else:
        label = "M4 - Fine-tuned Llama + RAG"

    return AdvisoryResponse(
        recommendation=cleaned["recommendation"],
        explanation=cleaned["explanation"],
        evidence=evidence,
        confidence=parsed["confidence"],
        next_action=cleaned["next_action"],
        safety_note=cleaned["safety_note"],
        model_config_used=label,
        fallback_used=fallback_used,
    )
