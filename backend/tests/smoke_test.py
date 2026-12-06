"""Offline smoke test: exercises the full API pipeline with MockProvider.

Run from backend/:
    MODEL_PROVIDER=mock python -m tests.smoke_test
"""
import os
import sys

os.environ.setdefault("MODEL_PROVIDER", "mock")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def main():
    client = TestClient(app)

    h = client.get("/health")
    assert h.status_code == 200, h.text
    print("health:", h.json())

    payload = {
        "context": {
            "crop": "rice",
            "state": "Uttarakhand",
            "soil_type": "loamy",
            "growth_stage": "vegetative",
            "weather": "heavy rainfall",
            "irrigation": "rainfed",
        },
        "question": "My rice crop is in vegetative stage and we received heavy rainfall. What should I do?",
    }
    r = client.post("/advisory", json=payload)
    assert r.status_code == 200, r.text
    body = r.json()
    for key in ("recommendation", "explanation", "confidence", "next_action",
                "safety_note", "evidence", "model_config_used"):
        assert key in body, f"missing key {key}"
    assert body["confidence"] in ("High", "Moderate", "Low")
    print("advisory OK:")
    print("  config:", body["model_config_used"])
    print("  confidence:", body["confidence"])
    print("  evidence items:", len(body["evidence"]))
    for e in body["evidence"][:2]:
        print(f"   - {e['title']} (score {e['score']:.3f}) [{e['source_family']}]")
    print("SMOKE TEST PASSED")


if __name__ == "__main__":
    main()
