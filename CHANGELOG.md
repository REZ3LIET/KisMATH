# Changelog

This repository is a fork of [espressoVi/KisMATH](https://github.com/espressoVi/KisMATH).
It forks from upstream commit `93b5f64` (2026-10-08, "Updated README").
This file lists every change the fork makes relative to upstream.

**Upstream files are not modified.** All fork changes are new files: the
`human_reasoning/` folder, `.gitignore`, and this changelog. The README has a
fork notice at the top only. Everything else is the upstream code and data.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). IDs such as
`M-07` or `P-09` refer to entries in
[`human_reasoning/DOCUMENTATION.md`](human_reasoning/DOCUMENTATION.md), the
detailed project log (findings, decisions, open problems).

## [Unreleased]

### Added
- `CHANGELOG.md` (this file).
- A fork notice at the top of `README.md`. It links to upstream and to this file.
- `human_reasoning/GUIDANCE.md`: current goals G-01…G-07 for this component. They serve the Benchmark sub-goal `B-G-01` (D-17).

### Changed
- `human_reasoning/DOCUMENTATION.md` restructured for agents first, people second (D-16, E-22). No entry was removed; all existing IDs are kept.
  - **Issue records (§2):** problem, cause, decisions, tests, solution, output, remaining. New records P-13 (input format), P-14 (node-id collisions) and P-15 (no gold reference) cover existing work.
  - **Test records (§3):** T-01…T-11 for the runs already made, including T-11, which shows the actual dataflow output for the robe problem.
  - **§0 Agent brief:** a summary for agents, plus `open_issues` / `next_actions` in the front matter.
  - **§9 Guidance changes:** GC-01…GC-05.
  - **New entries:** I-23 (dependencies a fresh container needs); D-16, D-17.

### Goals
- Added: G-01…G-07 (GC-01)
- Completed: G-01 Read human GSM8K solutions (GC-02); G-04 Explain paper vs code (GC-03); G-05 Visual human vs o3 comparison (GC-04). These goals were reached on 2026-12-02 and recorded on 2026-12-03.
- Dropped: G-06 Fix o3 graphs (GC-05, D-15)

## 2026-12-02 — Dataflow tracer (commit `be7c5e5`)

### Added
- `human_reasoning/src/dataflow_tracer.py`: a new tracer for **human** GSM8K solutions (M-07).
  - **Inputs:** it reads GSM8K's `<<expr=result>>` calculator notes directly.
  - **Edges:** each number in a calculation gets one source. Sources are tried in order:
    1. the nearest earlier result;
    2. a question number, each used once in order (M-09);
    3. a number word ("half" → ÷2, "one-fifth" → ÷5);
    4. a unit constant such as 60 or 7, only if a matching unit word appears in the problem (M-08).
  - **Unresolved numbers:** if no source fits, the number is reported, not guessed.
  - **Confidence:** each edge is marked `exact`, `ambiguous`, `inferred` or `implicit`.
  - **Node IDs:** question nodes use `q`-prefixed IDs, so they no longer collide with reasoning spans (I-19).
  - **CLI:**
    - `--testset` and `--limit` run the fixed test set.
    - `--gsm8k-first N [--split]` traces the first N rows of `openai/gsm8k`.
    - `--kismath-format` writes records with exactly the fields of KisMATH's `graph.json`. Tracer reports go to `<output>.report.json` (M-13).
- `human_reasoning/src/make_testset.py` and `human_reasoning/data/gsm8k_test50.json`: a fixed 50-problem test set (D-15).
  - Problems 1–10 are hand-picked.
  - The other 40 are a seeded random sample (seed 2026), taken from the problems in KisMATH's GSM8K sample that also have a published o3 graph.
- `human_reasoning/tests/test_dataflow.py`: hand-checked expected graphs (robe, marbles, dragons, glue sticks).
- `human_reasoning/DOCUMENTATION.md`: the living project log. It records events, findings, problems, decisions, modifications and actions under stable IDs.
- Comparison viewer additions (M-11):
  - a Dataflow / KisMATH tracer toggle in the human column;
  - a "Test set (dataflow)" filter;
  - edge styling by confidence;
  - a list of unresolved numbers.

  `export_comparison.py` gains `--dataflow`.

### Fixed
- `human_reasoning/src/annotations.py`: unannotated equations with leading-dot decimals (`.20*20 = 4`) are now read (M-10).
- Viewer: `#p<id>` links now open the requested problem (M-12).

### Changed
- `.gitignore`: also ignores `paper/`, `reports/`, `research_notes/`, `viz/svg/` and `outputs/figures/`.

## 2026-12-02 — Human-solution graphs (commit `188e216`)

### Added
- `human_reasoning/src/human_graphs.py`: builds CCGraphs from GSM8K's human solutions. It rewrites `<<expr=result>>` notes as `$...$` formulas, then runs upstream `TracerGSM8K.trace` unchanged.
  - Graphs use the same output schema as upstream `outputs/graph/gsm8k_graph.json`.
  - Sources: `--source hf|kismath`.
- `human_reasoning/src/annotations.py`: rewrites the annotations and adds a pass that checks unannotated arithmetic numerically.
- `human_reasoning/src/kismath_bridge.py`: imports upstream `utils/ParseGSM8K.py` without modifying it.
- `human_reasoning/src/export_comparison.py` and `human_reasoning/viz/index.html`: a local viewer comparing human and o3 graphs (serve with `python3 -m http.server` from `viz/`).
- `human_reasoning/README.md`: usage and known limits.
- `.gitignore`: Python caches, virtual environments, editor files, `graphify-out/` and generated viewer data. `human_reasoning/outputs/` holds only generated files and is ignored.

### Known issues
- Graphs from `human_graphs.py` inherit upstream's over-connection (I-08…I-10). Use `dataflow_tracer.py` for precise graphs.
- Open in the dataflow tracer:
  - value coincidences give `ambiguous` edges (P-09);
  - algebra and step-count answers cannot be traced (P-11);
  - some unannotated final lines are not read (P-12).
