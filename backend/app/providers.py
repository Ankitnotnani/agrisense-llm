"""Model providers: Ollama (local demo), HuggingFace+PEFT (fine-tuned), Mock (offline test)."""
from . import config


class OllamaProvider:
    name = "ollama"

    def __init__(self):
        import requests
        self._requests = requests

    def generate(self, prompt: str) -> str:
        r = self._requests.post(
            f"{config.OLLAMA_URL}/api/generate",
            json={"model": config.OLLAMA_MODEL, "prompt": prompt, "stream": False,
                  "options": {"temperature": 0.3, "num_predict": 512}},
            timeout=300,
        )
        r.raise_for_status()
        return r.json().get("response", "")


class HFProvider:
    name = "hf"

    def __init__(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        bnb = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
        )
        self.tok = AutoTokenizer.from_pretrained(config.HF_MODEL_ID)
        self.model = AutoModelForCausalLM.from_pretrained(
            config.HF_MODEL_ID, quantization_config=bnb, device_map="auto"
        )
        if config.HF_ADAPTER_PATH:
            from peft import PeftModel
            self.model = PeftModel.from_pretrained(self.model, config.HF_ADAPTER_PATH)
        self._torch = torch

    def generate(self, prompt: str) -> str:
        ids = self.tok(prompt, return_tensors="pt").to(self.model.device)
        with self._torch.no_grad():
            out = self.model.generate(**ids, max_new_tokens=512, temperature=0.3, do_sample=True)
        return self.tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)


class GroqProvider:
    """Hosted Llama 3.1 8B via Groq's free tier - for the deployed app where
    Ollama is not available. Needs GROQ_API_KEY (free at console.groq.com)."""

    name = "groq"

    def __init__(self):
        import requests
        if not config.GROQ_API_KEY:
            raise RuntimeError("MODEL_PROVIDER=groq needs GROQ_API_KEY set")
        self._requests = requests

    def generate(self, prompt: str) -> str:
        r = self._requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            json={
                "model": config.GROQ_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 700,
                "response_format": {"type": "json_object"},
            },
            timeout=120,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


class MockProvider:
    """Deterministic offline provider for integration tests and demos without a GPU.

    Produces the exact six-part JSON shape so the full API/RAG/safety pipeline
    can be verified anywhere. Clearly labelled; never use it for evaluation runs.
    """

    name = "mock"

    def generate(self, prompt: str) -> str:
        import json
        if "Devanagari" in prompt:
            return json.dumps({
                "recommendation": "[MOCK] मिट्टी की नमी, फसल की अवस्था और हाल की बारिश देखकर ही "
                                  "फैसला लें; बिना ज़रूरत सिंचाई या छिड़काव न करें।",
                "explanation": "[MOCK] सही कदम खेत की स्थिति और मिले हुए साक्ष्य पर निर्भर करता है।",
                "confidence": "Moderate",
                "next_action": "[MOCK] आज खेत की स्थिति जांचें और संदेह हो तो अपने KVK से सलाह लें।",
                "safety_note": "[MOCK] केवल सामान्य मार्गदर्शन; सटीक खुराक के लिए अपने KVK से पूछें।",
            }, ensure_ascii=False)
        return json.dumps({
            "recommendation": "[MOCK] Base your action on soil moisture, crop stage and recent rainfall; "
                              "avoid unnecessary irrigation or spraying.",
            "explanation": "[MOCK] The right action depends on the farm context and the retrieved evidence.",
            "confidence": "Moderate",
            "next_action": "[MOCK] Verify field conditions today and consult your KVK if unsure.",
            "safety_note": "[MOCK] General guidance only; consult your local KVK for exact doses.",
        })


def get_provider():
    if config.MODEL_PROVIDER == "hf":
        return HFProvider()
    if config.MODEL_PROVIDER == "groq":
        return GroqProvider()
    if config.MODEL_PROVIDER == "mock":
        return MockProvider()
    return OllamaProvider()
