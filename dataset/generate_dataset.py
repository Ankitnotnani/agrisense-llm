#!/usr/bin/env python3
"""AgriSense-LLM derived agricultural instruction dataset generator.

Produces synthetic, template-derived instruction records exactly as described
in the project report: each record is one farmer scenario (crop, state, soil,
growth stage, weather, irrigation, intent) with a farmer-style question and a
safe, source-attributed advisory answer. Records are DERIVED instruction data,
not individually collected expert Q&A - a separate expert-validated set is
required for final reliability evaluation.

Usage:
    python generate_dataset.py --n 500000 --out ./out
    python generate_dataset.py --n 20000 --seed 42 --out ./out

Outputs under --out:
    agrisense_instructions.jsonl   full deduplicated set
    train.jsonl / val.jsonl / test.jsonl   80/10/10 split
    stats.json   real generation counts
"""
import argparse
import hashlib
import json
import os
import random

CROPS = [
    "rice", "wheat", "maize", "sugarcane", "cotton", "soybean", "groundnut",
    "mustard", "chickpea", "pigeon pea", "lentil", "potato", "onion", "tomato",
    "brinjal", "okra", "cabbage", "cauliflower", "banana", "mango", "citrus",
    "apple", "millets", "barley", "sunflower",
]

STATES = [
    "Uttar Pradesh", "Uttarakhand", "Punjab", "Haryana", "Madhya Pradesh",
    "Bihar", "West Bengal", "Maharashtra", "Gujarat", "Rajasthan",
    "Karnataka", "Andhra Pradesh", "Telangana", "Tamil Nadu", "Kerala",
    "Odisha", "Assam", "Chhattisgarh", "Jharkhand", "Himachal Pradesh",
]

SOIL_TYPES = [
    "alluvial", "black", "red", "laterite", "sandy", "loamy", "clayey",
    "silt loam", "sandy loam", "saline-alkaline",
]

GROWTH_STAGES = [
    "land preparation", "sowing", "germination", "seedling", "vegetative",
    "tillering", "flowering", "fruit/pod setting", "grain filling", "maturity",
]

WEATHER = [
    "normal rainfall", "heavy rainfall", "dry spell", "high temperature",
    "low temperature / frost risk",
]

IRRIGATION = ["rainfed", "limited irrigation", "adequate irrigation", "drip irrigation", "unknown"]

INTENTS = [
    "irrigation", "nutrient management", "pest management", "disease management",
    "weed management", "sowing and varieties", "weather response",
    "harvest and storage", "soil preparation", "safety",
]

SOURCE_FAMILIES = {
    "irrigation": ("ICAR agro-advisory (irrigation scheduling)", "https://icar.gov.in/"),
    "nutrient management": ("ICAR / Soil Health Card nutrient guidance", "https://soilhealth.dac.gov.in/"),
    "pest management": ("ICAR integrated pest management guidance", "https://icar.gov.in/"),
    "disease management": ("ICAR / FAO plant health guidance", "https://www.fao.org/"),
    "weed management": ("ICAR weed management guidance", "https://icar.gov.in/"),
    "sowing and varieties": ("ICAR variety and sowing-window advisories", "https://icar.gov.in/"),
    "weather response": ("IMD/ICAR weather-based agro-advisories", "https://mausam.imd.gov.in/"),
    "harvest and storage": ("FAO post-harvest handling guidance", "https://www.fao.org/"),
    "soil preparation": ("ICAR land preparation guidance", "https://icar.gov.in/"),
    "safety": ("FAO/CIB&RC safe pesticide-use guidance", "https://www.fao.org/"),
}

QUESTION_TEMPLATES = {
    "irrigation": [
        "When should I irrigate my {crop} during {stage}?",
        "My {crop} is in {stage} stage and we had {weather}. Should I irrigate now?",
        "How do I manage irrigation for {crop} with {irrigation} in {state}?",
    ],
    "nutrient management": [
        "What nutrients should I give my {crop} at {stage}?",
        "Leaves of my {crop} look pale during {stage}. What should I check?",
        "How should I plan fertilizer for {crop} on {soil} soil?",
    ],
    "pest management": [
        "I see insect damage on my {crop} at {stage}. What should I do?",
        "How do I protect {crop} from pests during {stage}?",
        "There are caterpillars on my {crop}. What is the safe way to manage them?",
    ],
    "disease management": [
        "My {crop} shows spots on leaves during {stage}. What could it be and what should I do?",
        "How do I prevent fungal disease in {crop} after {weather}?",
        "What disease precautions should I take for {crop} in {state}?",
    ],
    "weed management": [
        "Weeds are growing fast in my {crop} field. When and how should I remove them?",
        "How do I manage weeds in {crop} during {stage}?",
    ],
    "sowing and varieties": [
        "Is this the right time to sow {crop} in {state}?",
        "Which type of {crop} variety should I choose for {soil} soil in {state}?",
    ],
    "weather response": [
        "{weather} is expected. What should I do for my {crop} at {stage}?",
        "How do I protect my {crop} from {weather}?",
    ],
    "harvest and storage": [
        "When should I harvest my {crop} and how do I store it safely?",
        "How do I know my {crop} is ready for harvest?",
    ],
    "soil preparation": [
        "How should I prepare my {soil} field before sowing {crop}?",
        "What should I do to improve my {soil} soil for {crop}?",
    ],
    "safety": [
        "What safety precautions should I follow while spraying on my {crop}?",
        "Is it safe to spray pesticides on {crop} during {weather}?",
    ],
}

ANSWER_BODIES = {
    "irrigation": (
        "Base irrigation on soil moisture, crop stage and recent rainfall rather than a fixed calendar. "
        "For {crop} at {stage}, check moisture at root depth; irrigate only when the soil starts to dry, "
        "and avoid irrigation after effective rainfall. With {irrigation}, prioritise critical stages and "
        "avoid waterlogging, especially on {soil} soils."
    ),
    "nutrient management": (
        "Use a recent soil test (Soil Health Card) to decide nutrient doses instead of guessing. "
        "For {crop} at {stage} on {soil} soil, apply balanced NPK as per the soil-test recommendation, "
        "prefer split nitrogen applications, and correct micronutrient deficiency only after confirming symptoms. "
        "Do not apply fertilizers in excess; it wastes money and can harm the crop and soil."
    ),
    "pest management": (
        "Follow integrated pest management: scout the field, correctly identify the pest, and act only if "
        "damage crosses the economic threshold for {crop} at {stage}. Prefer cultural and biological methods "
        "first (clean field, pheromone/light traps, conserving natural enemies). If a pesticide is truly needed, "
        "choose a product labelled for that pest and crop, and follow the label exactly."
    ),
    "disease management": (
        "Confirm the disease before treating: compare symptoms with local extension material or consult your "
        "Krishi Vigyan Kendra. For {crop} after {weather}, improve drainage and airflow, remove infected plant "
        "parts, and use resistant varieties where available. Use a fungicide only when the disease is identified "
        "and strictly as per the product label."
    ),
    "weed management": (
        "Keep the field weed-free during the critical early growth period of {crop}. At {stage}, prefer timely "
        "hoeing or mechanical weeding; mulch where practical. If herbicide is considered, use only a product "
        "registered for {crop}, at the labelled stage, and avoid spraying during {weather}."
    ),
    "sowing and varieties": (
        "Sow {crop} within the recommended window for {state}, using a variety recommended by your state "
        "agricultural university or ICAR institute for {soil} soils. Use certified, treated seed, maintain "
        "recommended spacing and seed rate, and ensure adequate soil moisture at sowing."
    ),
    "weather response": (
        "With {weather} expected during {stage}, act early: ensure field drainage before heavy rain, avoid "
        "spraying or fertilising just before rain, and delay irrigation during a wet spell. For heat or frost "
        "risk, use light irrigation, mulching or other locally recommended protection, and follow the "
        "district agro-advisory bulletins."
    ),
    "harvest and storage": (
        "Harvest {crop} at the recommended maturity sign and moisture level; avoid harvesting during or just "
        "after rain. Dry the produce properly before storage, use clean and dry storage structures, and check "
        "regularly for stored-grain pests. Proper drying and clean storage prevent most post-harvest losses."
    ),
    "soil preparation": (
        "Prepare the {soil} field with timely tillage suited to the soil moisture: avoid working the soil when "
        "it is too wet or too hard. Incorporate well-decomposed farmyard manure or compost, level the field for "
        "even water distribution, and take a soil sample for testing before finalising nutrient plans for {crop}."
    ),
    "safety": (
        "Safety first: read the product label, wear gloves, a mask and full-body clothing, never spray against "
        "the wind, and avoid spraying during {weather} or high heat. Store pesticides locked away from children, "
        "animals and food, never reuse empty containers, and wash hands and clothes after handling. In case of "
        "poisoning symptoms, seek medical help immediately and carry the product label."
    ),
}

NEXT_ACTIONS = {
    "irrigation": "Check soil moisture at 10-15 cm depth today and irrigate only if it feels dry.",
    "nutrient management": "Get a soil test done or check your Soil Health Card before the next application.",
    "pest management": "Scout 10 random plants today and count damaged plants before deciding on any spray.",
    "disease management": "Photograph the symptoms and confirm the diagnosis with your local KVK or extension officer.",
    "weed management": "Walk the field and remove weeds before they set seed.",
    "sowing and varieties": "Confirm the local sowing window and recommended varieties with your KVK or state agri department.",
    "weather response": "Follow the district agro-met advisory for the next 5 days and prepare drainage or protection now.",
    "harvest and storage": "Check grain/fruit maturity on a sample of plants before deciding the harvest date.",
    "soil preparation": "Collect a soil sample for testing before final land preparation.",
    "safety": "Keep protective equipment ready and read the label of any product before use.",
}

# Dosage-like patterns are never emitted; answers stay qualitative on purpose.
SAFETY_NOTE = (
    "This advisory is general guidance derived from public ICAR/FAO/Government of India material. "
    "For exact pesticide or fertilizer doses, pest identification, or persistent problems, consult your "
    "local Krishi Vigyan Kendra or agricultural extension officer."
)

CONFIDENCE_BY_INTENT = {
    "safety": "High", "irrigation": "High", "weed management": "High",
    "soil preparation": "High", "harvest and storage": "High",
    "weather response": "Moderate", "sowing and varieties": "Moderate",
    "nutrient management": "Moderate", "pest management": "Moderate",
    "disease management": "Moderate",
}


def make_record(rng: random.Random) -> dict:
    crop = rng.choice(CROPS)
    state = rng.choice(STATES)
    soil = rng.choice(SOIL_TYPES)
    stage = rng.choice(GROWTH_STAGES)
    weather = rng.choice(WEATHER)
    irrigation = rng.choice(IRRIGATION)
    intent = rng.choice(INTENTS)
    q = rng.choice(QUESTION_TEMPLATES[intent]).format(
        crop=crop, state=state, soil=soil, stage=stage, weather=weather, irrigation=irrigation
    )
    body = ANSWER_BODIES[intent].format(
        crop=crop, state=state, soil=soil, stage=stage, weather=weather, irrigation=irrigation
    )
    src_name, src_url = SOURCE_FAMILIES[intent]
    answer = (
        f"Recommendation: {body}\n"
        f"Why: {crop} at {stage} in {state} ({soil} soil, {weather}, {irrigation}) changes what is safe and effective.\n"
        f"Evidence: {src_name} ({src_url}).\n"
        f"Confidence: {CONFIDENCE_BY_INTENT[intent]}.\n"
        f"Next action: {NEXT_ACTIONS[intent]}\n"
        f"Safety note: {SAFETY_NOTE}"
    )
    return {
        "context": {
            "crop": crop, "state": state, "soil_type": soil, "growth_stage": stage,
            "weather": weather, "irrigation": irrigation, "intent": intent,
        },
        "question": q,
        "answer": answer,
        "source_family": src_name,
        "source_url": src_url,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=500000, help="target number of records (default 500000)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=str, default="./out")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)

    seen = set()
    records = []
    attempts = 0
    max_attempts = args.n * 5
    while len(records) < args.n and attempts < max_attempts:
        attempts += 1
        rec = make_record(rng)
        key_src = json.dumps(rec["context"], sort_keys=True) + "|" + rec["question"]
        h = hashlib.sha256(key_src.encode()).hexdigest()
        if h in seen:
            continue  # duplicate / quality filtering
        seen.add(h)
        records.append(rec)

    rng.shuffle(records)
    n = len(records)
    n_train = int(0.8 * n)
    n_val = int(0.1 * n)
    splits = {
        "train": records[:n_train],
        "val": records[n_train:n_train + n_val],
        "test": records[n_train + n_val:],
    }

    def dump(name, rows):
        path = os.path.join(args.out, name)
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return path

    full_path = dump("agrisense_instructions.jsonl", records)
    split_paths = {k: dump(f"{k}.jsonl", v) for k, v in splits.items()}

    stats = {
        "seed": args.seed,
        "target_records": args.n,
        "generated_records": n,
        "duplicates_removed": attempts - n,
        "note": ("Derived synthetic instruction data for format and domain adaptation; "
                 "NOT individually expert-validated. Use a separate expert-validated set for final evaluation."),
        "splits": {k: len(v) for k, v in splits.items()},
        "files": {"full": full_path, **split_paths},
        "coverage": {
            "crops": len(CROPS), "states": len(STATES), "soil_types": len(SOIL_TYPES),
            "growth_stages": len(GROWTH_STAGES), "weather_conditions": len(WEATHER),
            "irrigation_types": len(IRRIGATION), "intents": len(INTENTS),
        },
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
