#!/usr/bin/env python3
"""Export human vs. o3 (KisMATH) GSM8K graphs as one JSON file for the viewer.

Inputs:
  --human  graphs from human_graphs.py (default: outputs/gsm8k_kismath_human_graph.json)
  --llm    KisMATH's GSM8K/graph.json; downloaded from HF espressovi/KisMATH if omitted
  --dataflow  graphs from dataflow_tracer.py (default: outputs/gsm8k_test50_dataflow.json,
              skipped if missing); added as record["dataflow"] for the fixed test set
Output:
  viz/data.json -- one array, one record per line, keyed by GSM8K test row index.
"""
import argparse
import json
from pathlib import Path

import networkx as nx
from networkx.readwrite import json_graph

HUMAN_ROOT = Path(__file__).resolve().parents[1]
KISMATH_ROOT = HUMAN_ROOT.parent


def compact(sample):
    G = json_graph.adjacency_graph(sample["graph"])
    nodes = [[n, *G.nodes[n]["label"]] for n in G.nodes]          # [id, text, kind]
    # [u, v] or, for dataflow graphs, [u, v, confidence]
    edges = [[u, v, d["confidence"]] if "confidence" in d else [u, v] for u, v, d in G.edges(data=True)]
    q = [n for n in G if G.nodes[n]["label"][1] == "question"]
    depth = 0
    if "answer" in G:
        for s in q:
            for p in nx.all_simple_paths(G, s, "answer"):
                depth = max(depth, len(p) - 1)
    return {
        "question": sample["question"],   # question-node spans index into this copy
        "reasoning": sample["reasoning"],
        "nodes": nodes,
        "edges": edges,
        "stats": {"nodes": G.number_of_nodes(), "edges": G.number_of_edges(),
                  "question": len(q), "depth": depth},
        **({"report": sample["report"]} if "report" in sample else {}),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--human", type=Path, default=HUMAN_ROOT / "outputs" / "gsm8k_kismath_human_graph.json")
    ap.add_argument("--llm", type=Path, default=None)
    ap.add_argument("--output", type=Path, default=HUMAN_ROOT / "viz" / "data.json")
    ap.add_argument("--dataflow", type=Path, default=HUMAN_ROOT / "outputs" / "gsm8k_test50_dataflow.json")
    args = ap.parse_args()

    if args.llm is None:
        from huggingface_hub import hf_hub_download
        args.llm = Path(hf_hub_download("espressovi/KisMATH", "GSM8K/graph.json", repo_type="dataset"))
    human = json.loads(args.human.read_text())
    llm = json.loads(args.llm.read_text())
    dataflow = json.loads(args.dataflow.read_text()) if args.dataflow.exists() else {}
    original = json.loads((KISMATH_ROOT / "data" / "gsm8k" / "test.json").read_text())

    records = []
    for key in sorted(set(human) & set(llm), key=int):
        records.append({
            "id": key,
            "answer": human[key]["ground_truth"],
            "original": original[key]["original_answer"] if key in original else None,
            "human": compact(human[key]),
            "llm": compact(llm[key]),
            **({"dataflow": compact(dataflow[key])} if key in dataflow else {}),
        })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n]\n")
    n_df = sum("dataflow" in r for r in records)
    print(f"{len(records)} problems ({n_df} with dataflow graphs) -> {args.output}")


if __name__ == "__main__":
    main()
