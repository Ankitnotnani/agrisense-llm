"""Safety and grounding checks applied to every generated advisory."""
import re
from typing import List

from .schemas import EvidenceItem

# Dosage-like patterns the system refuses to emit (exact chemical doses must
# come from the product label or an expert, never from the model).
DOSAGE_PATTERNS = [
    r"\b\d+(\.\d+)?\s*(ml|millilitre|milliliter|l|litre|liter)\s*(per|/)\s*(litre|liter|l|acre|hectare|ha)\b",
    r"\b\d+(\.\d+)?\s*(g|gram|kg|kilogram)\s*(per|/)\s*(acre|hectare|ha)\b",
    r"\b\d+(\.\d+)?\s*(kg|g|ml)\s*(per|/)\s*(litre|liter|acre|ha|hectare)\b",
    r"\b\d+(\.\d+)?\s*%\s*(solution|spray)\b",
]

DOSAGE_REPLACEMENT = (
    "Use the exact dose printed on the product label or recommended by your "
    "soil test / local agricultural extension officer."
)

GENERIC_SAFETY_NOTE = (
    "This is general guidance from public ICAR/FAO/Government of India material. "
    "For exact pesticide or fertilizer doses, pest identification, or persistent "
    "problems, consult your local Krishi Vigyan Kendra (KVK) or extension officer."
)


def strip_dosages(text: str) -> tuple:
    """Remove dosage-like statements; returns (clean_text, was_modified)."""
    modified = False
    out = text
    for pat in DOSAGE_PATTERNS:
        new = re.sub(pat, DOSAGE_REPLACEMENT, out, flags=re.IGNORECASE)
        if new != out:
            modified = True
            out = new
    return out, modified


def grounding_check(advisory: dict, evidence: List[EvidenceItem]) -> dict:
    """Enforce evidence grounding and safe confidence.

    - No evidence retrieved -> confidence forced to Low + KVK fallback note.
    - Confidence capped at Moderate when retrieval scores are weak.
    """
    if not evidence:
        advisory["confidence"] = "Low"
        advisory["next_action"] = (
            "Consult your local Krishi Vigyan Kendra (KVK) or agricultural "
            "extension officer with details of your crop and symptoms."
        )
        advisory["safety_note"] = GENERIC_SAFETY_NOTE
        advisory["_low_evidence"] = True
        return advisory

    top = max(e.score for e in evidence)
    if top < 0.25 and advisory["confidence"] == "High":
        advisory["confidence"] = "Moderate"
    advisory["_low_evidence"] = False
    return advisory
