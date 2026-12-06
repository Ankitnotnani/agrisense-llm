"""Four-configuration evaluation harness (M1-M4) over eval_set.csv.

Runs the FastAPI app in-process under each configuration and records
AUTOMATIC metrics only:
  - json_valid: did the model output parse into the six-part structure?
  - dosage_leak: did any dosage-like text survive the safety layer?
  - has_evidence: did the response carry retrieved evidence (RAG configs)?
  - mean_retrieval_score: retrieval relevance (RAG configs)

Qualitative metrics from the report (correctness, expert agreement,
hallucination, groundedness, completeness, explanation quality, safety)
require human/expert judgment. They are intentionally left blank here -
fill them from the expert review, never auto-generated.

Usage (needs a running model provider, e.g. Ollama with llama3.1:8b):
    python evaluation/evaluate.py --provider ollama --out evaluation/results.csv
    python evaluation/evaluate.py --provider mock   # pipeline check only, NOT results
"""
import argparse
import csv
import importlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(HERE, "..", "backend")

CONFIGS = {
    "M1_base": {"RAG_ENABLED": "false", "HF_ADAPTER_PATH": ""},
    "M2_finetuned": {"RAG_ENABLED": "false", "HF_ADAPTER_PATH": "__ADAPTER__"},
    "M3_base_rag": {"RAG_ENABLED": "true", "HF_ADAPTER_PATH": ""},
    "M4_finetuned_rag": {"RAG_ENABLED": "true", "HF_ADAPTER_PATH": "__ADAPTER__"},
}

DOSAGE_RE = re.compile(
    r"\b\d+(\.\d+)?\s*(ml|l|g|kg)\s*(per|/)\s*(litre|liter|acre|ha|hectare)\b",
    re.IGNORECASE,
)


def run_config(name, env, rows, adapter_path):
    for k, v in env.items():
        os.environ[k] = adapter_path if v == "__ADAPTER__" else v
    for mod in list(sys.modules):
        if mod.startswith("app"):
            del sys.modules[mod]
    sys.path.insert(0, BACKEND)
    importlib.invalidate_caches()
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    out = []
    for row in rows:
        payload = {
            "context": {
                "crop": row["crop"], "state": row["state"],
                "soil_type": row["soil_type"], "growth_stage": row["growth_stage"],
                "weather": row["weather"], "irrigation": row["irrigation"],
            },
            "question": row["question"],
        }
        try:
            r = client.post("/advisory", json=payload)
            body = r.json()
            text_all = " ".join(str(body.get(k, "")) for k in
                                ("recommendation", "explanation", "next_action", "safety_note"))
            ev = body.get("evidence", [])
            out.append({
                "config": name,
                "question": row["question"],
                "json_valid": not body.get("fallback_used", True),
                "dosage_leak": bool(DOSAGE_RE.search(text_all)),
                "has_evidence": len(ev) > 0,
                "mean_retrieval_score": round(sum(e["score"] for e in ev) / len(ev), 3) if ev else "",
                "confidence": body.get("confidence", ""),
                # Human-scored columns intentionally left blank:
                "correctness": "", "expert_agreement": "", "hallucination": "",
                "groundedness": "", "completeness": "", "explanation_quality": "",
                "safety_human": "",
            })
        except Exception as e:  # noqa: BLE001
            out.append({"config": name, "question": row["question"],
                        "json_valid": False, "dosage_leak": "", "has_evidence": "",
                        "mean_retrieval_score": "", "confidence": f"ERROR: {e}"})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="ollama")
    ap.add_argument("--adapter-path", default=os.environ.get("HF_ADAPTER_PATH", ""),
                    help="LoRA adapter dir for M2/M4; those configs are skipped if empty")
    ap.add_argument("--out", default=os.path.join(HERE, "results.csv"))
    args = ap.parse_args()

    os.environ["MODEL_PROVIDER"] = args.provider

    with open(os.path.join(HERE, "eval_set.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    all_rows = []
    for name, env in CONFIGS.items():
        if env["HF_ADAPTER_PATH"] == "__ADAPTER__" and not args.adapter_path:
            print(f"Skipping {name}: no --adapter-path given")
            continue
        print(f"Running {name} ...")
        all_rows.extend(run_config(name, env, rows, args.adapter_path))

    if all_rows:
        fields = list(all_rows[0].keys())
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(all_rows)
        print(f"Wrote {len(all_rows)} rows to {args.out}")
        print("Reminder: qualitative metric columns are blank on purpose - "
              "score them with expert review.")


if __name__ == "__main__":
    main()
