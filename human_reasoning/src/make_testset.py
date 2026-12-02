#!/usr/bin/env python3
"""Create the fixed 50-problem GSM8K test set for the dataflow tracer (decision D-15).

Selection (deterministic):
  * hand-examined problems from DOCUMENTATION.md (robe, marbles, dragons, glue sticks,
    and known hard cases), then
  * a seeded random sample (seed 2026) from problems that are in KisMATH's local GSM8K
    sample AND have a published o3 graph, so human and o3 graphs stay comparable.

Writes human_reasoning/data/gsm8k_test50.json (tracked in git). Re-running reproduces it.
"""
import json
import random
from pathlib import Path

HUMAN_ROOT = Path(__file__).resolve().parents[1]
KISMATH_ROOT = HUMAN_ROOT.parent
OUT = HUMAN_ROOT / "data" / "gsm8k_test50.json"
SIZE, SEED = 50, 2026
HAND_PICKED = {
    "1": "robe: worked example (DOCUMENTATION §10)",
    "316": "marbles: fraction 2/5 in question",
    "432": "dragons: number words (three quarters, twice, one-fifth)",
    "856": "glue sticks: answer needs rounding up",
    "1035": "unannotated final step (5 x 7 = 35)",
    "1047": "algebra with a variable (5B + 4 = 19)",
    "350": "mixed number 1 1/2 in prose",
    "493": "currency and dollars -> cents answer",
    "1065": "repeated operand (100+100+100+80)",
    "1145": "currency in visible arithmetic",
}


def main():
    sample = json.loads((KISMATH_ROOT / "data" / "gsm8k" / "test.json").read_text())
    o3_ids = None
    data_json = HUMAN_ROOT / "viz" / "data.json"
    if data_json.exists():
        o3_ids = {r["id"] for r in json.loads(data_json.read_text())}
    pool = sorted((k for k in sample if (o3_ids is None or k in o3_ids) and k not in HAND_PICKED), key=int)
    random.seed(SEED)
    chosen = list(HAND_PICKED) + sorted(random.sample(pool, SIZE - len(HAND_PICKED)), key=int)
    problems = {
        k: {
            "question": sample[k]["question"],
            "answer": sample[k]["original_answer"],
            "ground_truth": sample[k]["ground_truth"],
            "why": HAND_PICKED.get(k, "random"),
        }
        for k in chosen
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "meta": {
            "source": "openai/gsm8k test split, via KisMATH data/gsm8k/test.json (keys = GSM8K test row index)",
            "size": len(problems), "seed": SEED,
            "rule": "hand-picked first, then seeded random sample from KisMATH sample ∩ published o3 graphs",
            "order": "first 10 = hand-picked (run these first, D-12)",
        },
        "problems": problems,
    }, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(problems)} problems -> {OUT}")


if __name__ == "__main__":
    main()
