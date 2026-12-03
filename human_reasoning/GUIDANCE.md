---
doc_type: guidance
level: low
component: KisMATH
updated: 2026-12-03
serves: "Benchmark B-G-01 (KisMATH CCGraphs for GSM8K); also B-G-04"
active_goals: [G-02, G-03]
achieved_goals: [G-01, G-04, G-05]
proposed_goals: [G-07]
dropped_goals: [G-06]
history: "DOCUMENTATION.md §9 (GC records) and ../CHANGELOG.md (### Goals)"
format: "Goal and GC templates in DOCUMENTATION.md §1. Canonical spec: Benchmark/DOCUMENTATION_FORMAT.md §7 (outside this repo)"
---

# human_reasoning — guidance

**For agents:** pick work from the `active` goals. Each goal lists the issues that block it. This file shows the current goals only; their history is in [DOCUMENTATION.md §9](DOCUMENTATION.md) and [../CHANGELOG.md](../CHANGELOG.md).

**Parent goal (outside this repo):** Benchmark `B-G-01`: GSM8K problems have CCGraphs in KisMATH's `graph.json` schema, built from human solutions and checked against hand-made graphs.

```
B-G-01 KisMATH CCGraphs for GSM8K
├── G-01  Read human GSM8K solutions with KisMATH          [achieved]
├── G-02  Precise human graphs (edges = values used)        [active]
├── G-03  Measure edge correctness                          [active]   (also B-G-04)
├── G-04  Explain paper vs code                             [achieved]
├── G-05  Visual human vs o3 comparison                     [achieved]
├── G-06  Fix o3 graphs                                     [dropped]
└── G-07  Graphs for the shared Benchmark problem set       [proposed]
```

### G-01 · Read human GSM8K solutions with the KisMATH extractor · status: achieved
- **goal:** KisMATH's extractor produces graphs from `openai/gsm8k` human solutions, in KisMATH's schema.
- **serves:** B-G-01
- **why:** KisMATH's published graphs exist only for o3 traces.
- **done when:** a full run has no failures and KisMATH's `Paths` reads the output.
- **progress:** done: 991 problems, 0 failures, 940/991 with ≥ 1 path (T-01, T-02).
- **set by:** user, 2026-12-02
- **links:** P-13, GC-01, GC-02

### G-02 · Precise human graphs: an edge exists only if the value is used · status: active
- **goal:** human-solution graphs where each edge is a value actually used (D-11), with a confidence on each edge.
- **serves:** B-G-01
- **why:** the KisMATH extractor over-connects (P-07). Its graphs do not meet D-11.
- **done when:** all hand-checked tests pass; P-09, P-11 and P-12 are fixed or accepted as limits by the user; the tracer runs on the problem set of G-07.
- **progress:** dataflow tracer (M-07): 10.0 vs 23.5 edges/graph; 4/4 hand-checked pass (T-06, T-07, T-08). Open: P-09, P-11, P-12.
- **set by:** user, 2026-12-02 (D-11, D-13…D-15)
- **links:** P-07, P-09, P-11, P-12, A-10, A-12, GC-01

### G-03 · Measure edge correctness · status: active
- **goal:** precision and recall of the dataflow graphs against a reference.
- **serves:** B-G-01, B-G-04
- **why:** 4 hand-checked graphs are too few to show that G-02 holds in general.
- **done when:** a silver or gold reference exists for a fixed set and precision/recall are reported.
- **progress:** no reference yet (P-15). Options: A-02 silver, A-04 gold.
- **set by:** user, 2026-12-02 (D-11)
- **links:** P-15, I-16, I-17, GC-01

### G-04 · Explain how the paper's algorithm and the code differ · status: achieved
- **goal:** know whether published graphs come from the paper's algorithm or the code, and why they over-connect.
- **serves:** B-G-01
- **why:** decides whether to reuse, fix or replace the extractor.
- **done when:** the cause of over-connection is located in code and the published graphs are reproduced.
- **progress:** done: code reproduces 288/300 published graphs; the paper-literal version under-connects (T-04; I-08…I-15, I-18).
- **set by:** agent (proposed, followed through), 2026-12-02
- **links:** GC-01, GC-03

### G-05 · Compare human and o3 graphs visually · status: achieved
- **goal:** a local viewer showing human and o3 graphs side by side.
- **serves:** B-G-01
- **why:** to inspect differences and failure cases by eye.
- **done when:** the viewer runs on localhost with both tracers.
- **progress:** done (M-05, M-11, M-12; T-09).
- **set by:** user, 2026-12-02 (D-06)
- **links:** GC-01, GC-04

### G-06 · Fix the o3 graphs · status: dropped
- **goal:** precise graphs for KisMATH's o3 traces.
- **serves:** B-G-01
- **why:** the o3 graphs have the same over-connection (P-07).
- **done when:** —
- **progress:** dropped 2026-12-02: the user limited scope to human traces (D-15).
- **set by:** agent (proposed), 2026-12-02
- **links:** D-15, GC-01, GC-05

### G-07 · Graphs for the shared Benchmark problem set · status: proposed
- **goal:** dataflow graphs, in KisMATH format, for the problem set chosen in Benchmark `B-G-03`.
- **serves:** B-G-01, Benchmark B-G-05
- **why:** the CAMA comparison needs the same problems.
- **done when:** `--kismath-format` output exists for every problem in the shared set, with a report file.
- **progress:** waits for Benchmark B-G-03.
- **set by:** agent (proposed), 2026-12-03
- **links:** M-13, GC-01
