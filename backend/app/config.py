"""Runtime configuration via environment variables.

MODEL_PROVIDER   ollama | groq | hf | mock   (default: ollama)
OLLAMA_URL       default http://localhost:11434
OLLAMA_MODEL     default llama3.1:8b
GROQ_API_KEY     for MODEL_PROVIDER=groq (free key at https://console.groq.com)
GROQ_MODEL       default llama-3.1-8b-instant (hosted Llama 3.1 8B)
HF_MODEL_ID      default meta-llama/Llama-3.1-8B-Instruct (needs HF auth + GPU)
HF_ADAPTER_PATH  optional LoRA adapter directory; when set, config counts as fine-tuned
RAG_ENABLED      true/false (default true)
RAG_INDEX_DIR    default ../rag_kb/index (relative to backend/)
RAG_TOP_K        default 4
ALLOWED_ORIGINS  comma-separated extra CORS origins (e.g. your Vercel URL)
"""
import os

MODEL_PROVIDER = os.environ.get("MODEL_PROVIDER", "ollama").lower()
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant")
HF_MODEL_ID = os.environ.get("HF_MODEL_ID", "meta-llama/Llama-3.1-8B-Instruct")
HF_ADAPTER_PATH = os.environ.get("HF_ADAPTER_PATH", "").strip()
RAG_ENABLED = os.environ.get("RAG_ENABLED", "true").lower() in ("1", "true", "yes")
RAG_INDEX_DIR = os.environ.get(
    "RAG_INDEX_DIR",
    os.path.join(os.path.dirname(__file__), "..", "..", "rag_kb", "index"),
)
RAG_TOP_K = int(os.environ.get("RAG_TOP_K", "4"))
ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]


def config_label() -> str:
    finetuned = bool(HF_ADAPTER_PATH)
    if not finetuned and not RAG_ENABLED:
        return "M1 - Base Llama (no RAG)"
    if finetuned and not RAG_ENABLED:
        return "M2 - Fine-tuned Llama (no RAG)"
    if not finetuned and RAG_ENABLED:
        return "M3 - Base Llama + RAG"
    return "M4 - Fine-tuned Llama + RAG"
