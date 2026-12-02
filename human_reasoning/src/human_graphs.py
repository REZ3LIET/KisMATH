#!/usr/bin/env python3
"""Build KisMATH-style causal graphs (CCGraphs) from GSM8K *human* solutions.

KisMATH extracts graphs from LLM chain-of-thought. This script runs the same
extractor (``TracerGSM8K.trace`` from ``utils/ParseGSM8K.py``) on the
human-written solutions in ``openai/gsm8k``, after rewriting their
``<<expr=result>>`` calculator annotations as ``$expr=result$`` formulas
(see ``annotations.py``).

The output JSON uses the same per-sample schema as KisMATH's
``outputs/graph/gsm8k_graph.json`` (``question``, ``reasoning``,
``model_answer``, ``ground_truth``, ``graph`` in networkx adjacency format),
so the KisMATH path and causality code can read it.

Examples (run from anywhere):
    python human_reasoning/src/human_graphs.py --split test --limit 20
    python human_reasoning/src/human_graphs.py --source kismath   # KisMATH's 991-problem sample, offline
    python human_reasoning/src/human_graphs.py --ids 316 42 --draw human_reasoning/outputs/figures
"""
import argparse
import json
import sys
from pathlib import Path

from networkx.readwrite import json_graph
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parent))
from annotations import annotate_to_reasoning, split_solution  # noqa: E402
from kismath_bridge import KISMATH_CONFIG, KISMATH_ROOT, TracerGSM8K, load_draw  # noqa: E402

HUMAN_ROOT = Path(__file__).resolve().parents[1]
GSM8K_CFG = KISMATH_CONFIG["datasets"]["gsm8k"]


class HumanTracerGSM8K(TracerGSM8K):
    """TracerGSM8K fed with human solutions instead of LLM output.

    Only the input side changes; ``trace`` and every helper it calls
    (formula parsing, sympy matching, pruning) are inherited unchanged.
    """

    def __init__(self):  # parent __init__ loads LLM output we do not have
        pass

    def build(self, question, answer_field):
        body, final = split_solution(answer_field)
        reasoning, n_formulas = annotate_to_reasoning(body)
        question = self._filter(question)
        graph = self.trace(final, reasoning, question)
        return question, reasoning, final, n_formulas, graph


def load_samples(source, split, ids, limit):
    """Yield ``(key, question, answer_field)``."""
    if source == "kismath":
        path = KISMATH_ROOT / GSM8K_CFG["files"]["test"]
        with open(path) as f:
            rows = {k: (v["question"], v["original_answer"]) for k, v in json.load(f).items()}
    else:
        from datasets import load_dataset

        data = load_dataset(*GSM8K_CFG["name"])[split]  # ["openai/gsm8k", "main"]
        wanted = ids if ids else range(len(data))
        rows = {str(i): (data[int(i)]["question"], data[int(i)]["answer"]) for i in wanted}
    keys = [k for k in (ids or rows) if k in rows]
    if limit:
        keys = keys[:limit]
    for key in keys:
        yield key, *rows[key]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", choices=["hf", "kismath"], default="hf",
                   help="hf: download openai/gsm8k; kismath: KisMATH's data/gsm8k/test.json sample (offline)")
    p.add_argument("--split", default="test", choices=["train", "test"], help="GSM8K split (hf only)")
    p.add_argument("--ids", nargs="*", default=None, help="only these row indices / keys")
    p.add_argument("--limit", type=int, default=None, help="stop after N problems")
    p.add_argument("--output", type=Path, default=None, help="output JSON path")
    p.add_argument("--draw", type=Path, default=None,
                   help="also save one PDF per graph here via KisMATH's Draw (needs LaTeX)")
    return p.parse_args()


def main():
    args = parse_args()
    tag = "kismath" if args.source == "kismath" else args.split
    output = args.output or HUMAN_ROOT / "outputs" / f"gsm8k_{tag}_human_graph.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    draw = load_draw()() if args.draw else None
    if draw:
        args.draw.mkdir(parents=True, exist_ok=True)

    tracer = HumanTracerGSM8K()
    result, failures = {}, {}
    samples = list(load_samples(args.source, args.split, args.ids, args.limit))
    for key, question, answer_field in tqdm(samples, desc="tracing"):
        try:
            question, reasoning, final, n_formulas, graph = tracer.build(question, answer_field)
        except Exception as exc:  # one bad sample must not stop the run
            failures[key] = f"{type(exc).__name__}: {exc}"
            continue
        result[key] = {
            "unique_id": f"gsm8k/{tag}/{key}",
            "ground_truth": final,
            "question": question,
            "reasoning": reasoning,
            "model_answer": final,      # human solution: answer == ground truth
            "source": "human",
            "n_formulas": n_formulas,
            "graph": json_graph.adjacency_data(graph),
        }
        if draw:
            try:
                draw(graph, question=question, reasoning=reasoning, answer=final,
                     output_file=str(args.draw / f"{key}.pdf"))
            except Exception as exc:
                failures[f"{key}:draw"] = f"{type(exc).__name__}: {exc}"

    with open(output, "w") as f:
        json.dump(result, f, indent=4)
    if failures:
        with open(output.with_suffix(".failures.json"), "w") as f:
            json.dump(failures, f, indent=4)
    print(f"{len(result)} graphs -> {output}  ({len(failures)} failures)")


if __name__ == "__main__":
    main()
