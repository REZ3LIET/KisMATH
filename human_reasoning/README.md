# human_reasoning

Part of a fork of [espressoVi/KisMATH](https://github.com/espressoVi/KisMATH); every change from upstream is listed in [`../CHANGELOG.md`](../CHANGELOG.md).

Builds KisMATH causal graphs (CCGraphs) from the **human-written** solutions in
[`openai/gsm8k`](https://huggingface.co/datasets/openai/gsm8k), using KisMATH's own
graph extractor (`utils/ParseGSM8K.py::TracerGSM8K.trace`) unchanged.

GSM8K marks each calculation as `<<expr=result>>`. The KisMATH extractor expects
`$...$` formulas, so `src/annotations.py` rewrites each calculation as one formula:

```
Solomon had 20+50 = <<20+50=70>>70 marbles.   ->   Solomon had $20+50=70$ marbles.
```

Steps without an annotation (e.g. `5 seconds x 7 bottles = 35`) are converted too,
but only when the left side really evaluates to the stated result.

## Files

| File | Role |
|---|---|
| `src/human_graphs.py` | CLI: load GSM8K, build graphs, write JSON (optionally PDFs) |
| `src/annotations.py` | `<<expr=result>>` → `$expr=result$` rewrite |
| `src/kismath_bridge.py` | Imports KisMATH modules (`TracerGSM8K`, `Draw`, `config.toml`) |
| `src/export_comparison.py` | Joins human graphs with KisMATH's o3 graphs into `viz/data.json` |
| `viz/index.html` | Human vs o3 comparison viewer (reads `viz/data.json`) |

## Comparison viewer

`outputs/` and `viz/data.json` are generated and git-ignored. To rebuild and view:

```bash
python human_reasoning/src/human_graphs.py --source kismath
python human_reasoning/src/export_comparison.py     # downloads espressovi/KisMATH GSM8K/graph.json
cd human_reasoning/viz && python3 -m http.server 8777 --bind 127.0.0.1
```

## Usage

Run from anywhere; paths resolve relative to the KisMATH root.

```bash
python human_reasoning/src/human_graphs.py --split test               # all 1319 test problems
python human_reasoning/src/human_graphs.py --split train --limit 500
python human_reasoning/src/human_graphs.py --source kismath           # KisMATH's 991-problem sample, offline
python human_reasoning/src/human_graphs.py --ids 316 42 --draw human_reasoning/outputs/figures  # needs LaTeX
```

Output: `human_reasoning/outputs/gsm8k_<split>_human_graph.json`, keyed by GSM8K row
index, in the same schema as KisMATH's `outputs/graph/gsm8k_graph.json`, plus
`source: "human"` and `n_formulas`. That means `src/Graph.py` (`Paths`) can read it.
Samples that fail go to a `.failures.json` file next to the output.

## Dataflow tracer (precise human graphs)

`src/dataflow_tracer.py` links each number in a calculation to exactly one source (nearest earlier result, then a question number or number word, then a unit constant) and marks every edge `exact`, `ambiguous`, `inferred` or `implicit`. See DOCUMENTATION.md M-07.

```bash
python human_reasoning/src/dataflow_tracer.py                                   # fixed 50-problem test set -> outputs/gsm8k_test50_dataflow.json
python human_reasoning/src/dataflow_tracer.py --gsm8k-first 50 --kismath-format # first 50 openai/gsm8k test rows, KisMATH graph.json schema
                                                                # -> outputs/gsm8k_test_first50_dataflow.json (+ .report.json)
python -m pytest human_reasoning/tests                                        # hand-checked graphs
```

With `--kismath-format` each record has exactly KisMATH's fields (`unique_id`, `ground_truth`, `question`, `reasoning`, `model_answer`, `graph`); load a graph with `networkx.readwrite.json_graph.adjacency_graph(record["graph"])`. Question node ids start with `q`.

## Dependencies

KisMATH's `requirements.txt` plus packages it imports but does not list:

```bash
pip install toml networkx sympy "antlr4-python3-runtime==4.11" jinja2 openai tqdm matplotlib datasets numpy
```

## Known limits

- Rewritten formulas use the annotation's expression, so units inside a visible
  calculation are dropped (`78 * 2 kgs = 156` → `$78 \times 2=156$`).
- About 5% of problems (50 of 991 in the KisMATH sample) give an answer-only graph,
  because the final step is rounding, a unit change (dollars → cents) or algebra
  that is not written as arithmetic.
