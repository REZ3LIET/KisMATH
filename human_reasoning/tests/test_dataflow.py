"""Hand-checked graphs for the dataflow tracer (run: python -m pytest human_reasoning/tests).

Edges are written as (source label, target label); the answer node is "ANS".
Each expected set is the correct dependency graph worked out by hand
(DOCUMENTATION.md §10 for the robe problem).
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from dataflow_tracer import DataflowTracer  # noqa: E402

PROBLEMS = json.loads((ROOT / "data" / "gsm8k_test50.json").read_text())["problems"]

EXPECTED = {
    "1": {   # robe: 2 bolts blue, half that much white
        ("2", "2/2"), ("half", "2/2"), ("2/2", "1"),
        ("2", "2+1"), ("1", "2+1"), ("2+1", "3"), ("3", "ANS"),
    },
    "316": {  # marbles
        ("20", "20+50"), ("50", "20+50"), ("20+50", "70"),
        ("2/5", "2/5*20"), ("20", "2/5*20"), ("2/5*20", "8"),
        ("8", "8+70"), ("70", "8+70"), ("8+70", "78"),
        ("78", "78*2"), ("2", "78*2"), ("78*2", "156"), ("156", "ANS"),
    },
    "432": {  # dragons: number words
        ("100", "100*(3/4)"), ("three quarters", "100*(3/4)"), ("100*(3/4)", "75"),
        ("twice", "2*75"), ("75", "2*75"), ("2*75", "150"),
        ("150", "150/5"), ("one-fifth", "150/5"), ("150/5", "30"), ("30", "ANS"),
    },
    "856": {  # glue sticks: answer is 6.75 rounded up
        ("27", "27*2"), ("2", "27*2"), ("27*2", "54"),
        ("54", "54/8"), ("8", "54/8"), ("54/8", "6.75"), ("6.75", "ANS"),
    },
}


def edges(key):
    p = PROBLEMS[key]
    _, _, G, _ = DataflowTracer().trace(p["question"], p["answer"])
    lab = lambda n: "ANS" if n == "answer" else G.nodes[n]["label"][0]
    return {(lab(u), lab(v)) for u, v in G.edges}


@pytest.mark.parametrize("key", sorted(EXPECTED))
def test_hand_checked_graph(key):
    got = edges(key)
    assert got == EXPECTED[key], f"missing {EXPECTED[key] - got}; extra {got - EXPECTED[key]}"
