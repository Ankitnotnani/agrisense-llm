"""Prompt construction and model-output parsing for the six-part advisory."""
import json
import re
from typing import List, Optional

from .schemas import EvidenceItem

SYSTEM_PROMPT = """You are AgriSense, an agricultural advisory assistant for Indian farmers.
You give practical, safe, evidence-grounded advice for the farmer's exact context.

Rules:
- Answer ONLY as a JSON object with exactly these keys:
  "recommendation", "explanation", "confidence", "next_action", "safety_note"
- "confidence" must be one of: "High", "Moderate", "Low".
- NEVER give exact pesticide or fertilizer doses (no ml/litre, g/acre, kg/ha numbers).
  Instead say to follow the product label or soil-test recommendation.
- If the retrieved evidence does not cover the question, say so honestly and set
  confidence to "Low", and advise consulting the local Krishi Vigyan Kendra (KVK).
- Keep language simple and practical, as if speaking to a farmer.
- Do not invent sources. Evidence is supplied separately by the system.
"""


LANGUAGE_RULE_EN = (
    "Write the values of \"recommendation\", \"explanation\", \"next_action\" and "
    "\"safety_note\" in simple English."
)

LANGUAGE_RULE_HI = (
    "IMPORTANT: Write the values of \"recommendation\", \"explanation\", "
    "\"next_action\" and \"safety_note\" in Hindi (Devanagari script), in simple "
    "everyday words a farmer uses. Keep the JSON keys and the \"confidence\" "
    "value (High / Moderate / Low) in English exactly as specified."
)


def build_prompt(context_block: str, question: str, evidence: List[EvidenceItem],
                 language: str = "en") -> str:
    ev_text = "No evidence retrieved."
    if evidence:
        ev_text = "\n\n".join(
            f"[E{i+1}] {e.title} (Source: {e.source_family}, {e.source_url})\n{e.excerpt}"
            for i, e in enumerate(evidence)
        )
    lang_rule = LANGUAGE_RULE_HI if language == "hi" else LANGUAGE_RULE_EN
    return (
        f"{SYSTEM_PROMPT}\n"
        f"{lang_rule}\n\n"
        f"FARM CONTEXT:\n{context_block}\n\n"
        f"RETRIEVED EVIDENCE:\n{ev_text}\n\n"
        f"FARMER'S QUESTION:\n{question}\n\n"
        f"JSON answer:"
    )


_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_model_output(text: str) -> Optional[dict]:
    """Extract the advisory JSON from raw model text; None if unparseable."""
    m = _JSON_RE.search(text or "")
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    required = {"recommendation", "explanation", "confidence", "next_action", "safety_note"}
    if not required.issubset(obj):
        return None
    if obj["confidence"] not in ("High", "Moderate", "Low"):
        obj["confidence"] = "Low"
    return {k: str(obj[k]) for k in required}
