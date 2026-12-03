---
title: "human_reasoning — project log: CCGraphs for human GSM8K solutions and the KisMATH extractor"
created: 2026-12-02
updated: 2026-12-02
status: active            # active | paused | done
scope: "Build KisMATH-style causal graphs (CCGraphs) from GSM8K human solutions, compare them with KisMATH's o3 graphs, and judge whether the extraction algorithm produces valid causal graphs."
repo_root: workdir/KisMATH            # all paths below are relative to this unless marked otherwise
companion_files:
  readme: human_reasoning/README.md
  code: human_reasoning/src/
  viewer: human_reasoning/viz/index.html
  research_report: "reports/GSM8K MATH causal graph datasets.md"
  research_notes: "research_notes/GSM8K MATH causal graph datasets/"
  paper_pdf: paper/2026.tacl-1.59.pdf
id_counters:           # next free number per prefix; bump when you add an entry
  E: 22
  I: 23
  P: 13
  D: 16
  M: 14
  A: 13
---

# human_reasoning — project log

## 0. How to read and update this file

**Audience.** People reading the project history, and LLM agents (e.g. Claude Code) that need the current state before acting. Sections 1–2 are the quick orientation; sections 4–9 are the detailed record.

**Stable IDs.** Every entry has an ID that never changes and is never reused. Cross-reference by ID.

| Prefix | Meaning | Section |
|---|---|---|
| `E-nn` | Event: something that happened, in time order | §4 |
| `I-nn` | Inference / finding (a claim we believe, with evidence) | §5 |
| `P-nn` | Problem (bug, limitation, failure) with status | §6 |
| `D-nn` | Decision (question → answer, who decided) | §7 |
| `M-nn` | Design modification (change to code or method) | §8 |
| `A-nn` | Action item with status | §9 |

**Evidence labels** (every finding carries one or more):

| Label | Meaning |
|---|---|
| `[RUN]` | We executed code and observed the result (command or script named) |
| `[CODE]` | Read directly in source (file:line) |
| `[PAPER]` | Stated in the KisMATH paper (section/page) |
| `[EXT]` | From external research (see the research report) |
| `[INFER]` | Our reasoning from the above; not directly measured |

**Statuses.** Problems: `open` · `mitigated` · `fixed` · `wontfix`. Actions: `proposed` · `in progress` · `done` · `blocked` · `dropped`. Decisions: `decided (user)` · `default (agent)` — agent defaults are open to change by the user.

**Update protocol (for agents).**
1. Append; do not rewrite history. If an earlier entry is wrong, add a new entry that corrects it and mark the old one `superseded by X-nn` — do not delete it.
2. Take the next free number from `id_counters` in the front matter and increment it.
3. Update `updated:` in the front matter and the snapshot in §2.
4. Dates are absolute (YYYY-MM-DD).
5. Ask the user design questions in chat; record the answer in §7 (don't leave open questions in this file).
6. User preferences that bind agents: never `git commit`/`push` (user commits); do not publish claude.ai artifacts without asking — use localhost or SVG files (D-07).

## 1. Context and goal

- **KisMATH** (Saha et al., TACL 2026, [paper](https://aclanthology.org/2026.tacl-1.59/)) extracts **CCGraphs** — directed acyclic graphs whose nodes are numbers/expressions in a math solution and whose edges say "this value was used to compute that value" — from **o3** chain-of-thought traces on GSM8K, MATH500 and AIME.
- **This project** reuses KisMATH's extractor on the **human-written solutions** in `openai/gsm8k`, compares the two, and checks whether the extractor (and the algorithm in the paper) produce *valid* causal graphs.
- **"Valid" / "good" causal graph (working definition, D-11):** an edge u → v exists iff the value of u is actually used to compute v. Measured as **precision** (share of drawn edges that are real) and **recall** (share of real edges that were drawn).

## 2. Current state snapshot (2026-12-02)

| Area | State |
|---|---|
| Original human pipeline (`human_graphs.py`) | Works on all 991 KisMATH GSM8K problems; inherits KisMATH's over-connection (I-08…I-10) |
| **Dataflow tracer** (`dataflow_tracer.py`, M-07) | Precise graphs for human solutions: on the fixed 50-problem test set, 10.0 edges/graph vs 23.5 (old), 4 hand-checked graphs exact, 4/50 answer-only (I-20) |
| Fixed test set | `data/gsm8k_test50.json` — 10 hand-picked + 40 seeded random (D-15) |
| Comparison viewer | `viz/index.html` on localhost:8777 (D-07); human column toggles Dataflow / KisMATH tracer on the 50 test problems (M-11) |
| Main conclusion | Paper's algorithm (as written) under-connects, KisMATH code over-connects (I-18); source-tracing fixes most of it for human text |
| Ground truth | None published at number level (I-16); silver reference possible (I-17) |
| Open issues | Value coincidences (P-09), algebra / counting answers (P-11) |

## 3. File map

| Path | Role | Tracked in git? |
|---|---|---|
| `human_reasoning/src/human_graphs.py` | CLI: load GSM8K → rewrite → `TracerGSM8K.trace` → JSON (KisMATH schema) | yes |
| `human_reasoning/src/annotations.py` | `<<expr=res>>` → `$expr=res$` rewrite; verified plain-equation pass | yes |
| `human_reasoning/src/kismath_bridge.py` | Imports KisMATH modules (handles `config.toml` cwd + bare imports) | yes |
| `human_reasoning/src/export_comparison.py` | Joins human + o3 graphs into `viz/data.json` | yes |
| `CHANGELOG.md` (repo root) | Every fork change vs upstream `espressoVi/KisMATH` @ `93b5f64`; update it with every change | yes |
| `human_reasoning/src/dataflow_tracer.py` | **Dataflow tracer** (M-07): one source per operand; CLI over the test set | yes |
| `human_reasoning/src/make_testset.py` | Builds the fixed test set (deterministic, seed 2026) | yes |
| `human_reasoning/data/gsm8k_test50.json` | Fixed 50-problem test set (D-15) | yes |
| `human_reasoning/tests/test_dataflow.py` | Hand-checked expected graphs (robe, marbles, dragons, glue sticks); `python -m pytest human_reasoning/tests` | yes |
| `human_reasoning/outputs/gsm8k_test{10,50}_dataflow.json` | Dataflow tracer output | no (generated) |
| `human_reasoning/viz/index.html` | Comparison viewer (summary, scatter, side-by-side graphs) | yes |
| `human_reasoning/viz/data.json` | Viewer data, 983 problems, 4.3 MB | no (generated) |
| `human_reasoning/outputs/gsm8k_kismath_human_graph.json` | Human graphs for 991 problems | no (generated) |
| `paper/2026.tacl-1.59.pdf` | KisMATH paper | no |
| `reports/`, `research_notes/` | Deep-research report and notes on ground-truth datasets | no |
| `/workspaces/Portfolio/graphify-out/` | Knowledge graph of this repo (graphify) | outside repo |
| Scratchpad (session temp, may be deleted): `paper_vs_impl.py`, `directional.py`, `compare10.py` | Experiment scripts for E-12/E-13 | no — see A-06 |

**Rebuild commands** (from `workdir/KisMATH`):
```bash
python human_reasoning/src/human_graphs.py --source kismath            # → outputs/gsm8k_kismath_human_graph.json
python human_reasoning/src/make_testset.py                             # → data/gsm8k_test50.json (already committed)
python human_reasoning/src/dataflow_tracer.py [--limit 10]             # → outputs/gsm8k_test{10,50}_dataflow.json
python human_reasoning/src/dataflow_tracer.py --gsm8k-first 50 --kismath-format  # → outputs/gsm8k_test_first50_dataflow.json (+ .report.json)
python -m pytest human_reasoning/tests                                 # hand-checked graphs (needs pytest)
python human_reasoning/src/export_comparison.py                        # → viz/data.json (downloads o3 graphs from HF)
cd human_reasoning/viz && python3 -m http.server 8777 --bind 127.0.0.1 # → http://127.0.0.1:8777/
```
Dependencies: `toml networkx sympy "antlr4-python3-runtime==4.11" jinja2 openai tqdm matplotlib datasets numpy` (several missing from KisMATH's `requirements.txt`, P-05).

## 4. Chronological log

| ID | Date | Event | Outcome / links |
|---|---|---|---|
| E-01 | 2026-12-02 | Built a graphify knowledge graph of KisMATH (215 nodes, 478 edges, 19 communities) | Orientation; god nodes `Tracer`, `TracerGSM8K`, `Prompter` |
| E-02 | 2026-12-02 | Created `human_reasoning/src` to build graphs from `openai/gsm8k`, reusing `TracerGSM8K` unchanged | M-01, M-02, D-01, D-02, D-03 |
| E-03 | 2026-12-02 | First full run on 991 KisMATH GSM8K problems: 0 failures, 78 answer-only graphs | P-01, P-02 → M-03, M-04 |
| E-04 | 2026-12-02 | After fixes: 50 answer-only; HF download path tested (200 train → 11 answer-only); KisMATH `Paths` reads output (940/991 have ≥1 path) | I-04, I-05 |
| E-05 | 2026-12-02 | Located KisMATH's o3 traces: HF `espressovi/KisMATH`, `GSM8K/graph.json` (983 problems, same keys); compared 3 problems + all 983 | I-06, I-07 |
| E-06 | 2026-12-02 | Built comparison viewer; published as private claude.ai artifact without asking | D-07 (user objected) |
| E-07 | 2026-12-02 | Served viewer on localhost:8777; fixed mojibake (missing charset) and unconverted LaTeX fractions | P-03 → M-05 |
| E-08 | 2026-12-02 | Added KisMATH `.gitignore` and `human_reasoning/outputs/.gitignore` | D-08 |
| E-09 | 2026-12-02 | Robe problem (#1) screenshot raised the over-connection issue; identified the code functions responsible | I-08, I-09, I-10 |
| E-10 | 2026-12-02 | Updated graphify incrementally (280 nodes, 611 edges, 21 communities) | — |
| E-11 | 2026-12-02 | Downloaded the paper (gitignored); compared Algorithm 1 with the code | I-11, I-12, I-14, I-15. Note: an earlier claim that `paper/` was ignored was wrong (a failed command chain skipped the write) — fixed in E-14 |
| E-12 | 2026-12-02 | Ran code vs paper-literal variants on 300 sampled o3 problems (first 983-problem attempt timed out) | I-12, I-13, P-06 |
| E-13 | 2026-12-02 | Started 10-problem test of a "directional" extractor; user stopped it before results | M-06, D-12 |
| E-14 | 2026-12-02 | Deep research for published ground-truth graphs (3 researchers + writer); `paper/`, `reports/`, `research_notes/` gitignored | I-16, I-17, report |
| E-15 | 2026-12-02 | Walked through the robe problem for o3 and human solutions; verified the human graph's 14 edges against data | §10 worked example; created this file |
| E-16 | 2026-12-02 | User chose graph shape, location and scope for the fix | D-13, D-14, D-15 |
| E-17 | 2026-12-02 | Built fixed test set and dataflow tracer; 4 hand-checked tests pass after fixing a fraction-grouping bug and a node-id collision | M-07, I-19 |
| E-18 | 2026-12-02 | Ran 10 problems (D-12), fixed implicit-constant misfire; extended to 50; fixed repeated question values and leading-dot decimals | I-20, P-08, P-10, M-08…M-10 |
| E-19 | 2026-12-02 | User chose to show dataflow graphs in the local viewer (next-step option 2); exporter and viewer extended, checked by running the page in jsdom | M-11, M-12 |
| E-20 | 2026-12-02 | User asked for the tracer on the first 50 GSM8K rows, exported in KisMATH `graph.json` format (human graphs only) | M-13, I-22, P-12 |
| E-21 | 2026-12-03 | Added root `CHANGELOG.md` (all fork changes vs upstream `espressoVi/KisMATH` @ `93b5f64`) and a fork notice in the root README | — |

## 5. Findings and inferences

### 5.1 About the human-solution pipeline
- **I-01** — `TracerGSM8K` accepts any text whose math is in `$…$` and whose answer is passed in; only its input layer (`__call__`, `_preprocess`, `_get_formulas`, `_strip_context`, `_filter`) assumes o3's output format. `[CODE]` `utils/ParseGSM8K.py:25-50,148-182,214`
- **I-02** — The o3 prompt (`templates/gsm8k/system.txt`) enforces exactly the format the tracer parses: all math in `$…$`, no `$` for money, answer as `(53)`. `[CODE]`
- **I-03** — GSM8K solution **text** is human-written, but the `<<expr=result>>` calculator tags were added by hard-coded logic plus a fine-tuned language model ("highly unlikely to be incorrect … not uncommon to ignore some lines"). So human graphs = human prose + machine-added calculations. `[EXT]` Cobbe et al. 2021, App. C — *supersedes the earlier description of the tags as human annotations*
- **I-04** — After M-03/M-04, 50/991 (≈5%) human graphs contain only the answer node. Causes: final step written in words (rounding "6.75 → 7"), unit changes (dollars → cents), algebra (`2(3)+4`). `[RUN]` `human_graphs.py --source kismath`
- **I-05** — Output is schema-compatible with KisMATH: `src/Graph.py` `Paths.create_paths` finds paths for 940/991 problems. `[RUN]`

### 5.2 Human vs o3 graphs
- **I-06** — Medians over 983 shared problems (human vs o3): reasoning length 218 vs 245 chars; nodes 11 vs 13; edges 22 vs 33; longest question→answer chain 4 vs 5; answer-only graphs 50 vs 0. `[RUN]`
- **I-07** — o3 graphs are larger mainly because o3 restates each given number as its own formula (`Blue fiber required: $2$`) and writes every step as math; it is not evidence of different reasoning. o3 has 0 answer-only graphs because KisMATH kept only correct answers and hand-fixed ≈10% of graphs. `[RUN]` `[PAPER]` §3.1 `[INFER]`

### 5.3 Why the graphs are over-connected (code)
- **I-08** — `_node_expansion` recurses with `formula["parsed"]` — **all sides of the matched term's equation** — so both sides of `a = b` get identical parents, and no edge is ever drawn between the two sides of one equation. `[CODE]` `ParseGSM8K.py:67-85` `[RUN]` robe example
- **I-09** — `_node_expansion` links **every** earlier matching term, not the nearest producer, creating shortcut edges (e.g. question `2` → `3`). `_prune_graph` never removes them. `[CODE]` `:67-85, :184-212`
- **I-10** — `_match` compares every pair of sub-expressions of sympy trees with `simplify(i-j)==0` **or** `simplify(i+j)==0`. sympy stores `a/b` as `a·b⁻¹`, so every division contains `-1` and `b⁻¹`; e.g. `1/2` → `[1, 2, -1, 1/2]`. Result: `½` matches anything containing `1` or `2`, and unrelated divisions match each other. `[CODE]` `:87-100` `[RUN]`

### 5.4 Paper vs implementation
- **I-11** — Paper Algorithm 1 (`[PAPER]` §3.1, p.4) recurses on the single matched node and defines MATCH as "exact string match or parse trees share a common node". Taken literally this **cannot link a result to its own computation** (`3` shares no tree node with `2 + 1`), so graphs fall apart: 267/300 answer-only in our literal variant. `[RUN]` E-12
- **I-12** — The code reproduces the published o3 edge sets exactly for **288/300** sampled problems (the other 12 timed out at 10 s). The published dataset is therefore the code's output, not the paper's algorithm. `[RUN]` E-12
- **I-13** — Mean graph size on the 300 sample: published 13.9 nodes / 39.3 edges; code 13.7 / 38.2; paper-literal recursion only 10.4 / 18.8 (8 answer-only); + literal common-node MATCH 1.7 / 1.6 (267 answer-only). Paper Table 1 reports 14.2 ± 4.6 nodes, 40.8 ± 30.4 edges. `[RUN]` `[PAPER]`
- **I-14** — Undocumented behaviour in the code: value matching via `simplify`, sign-flip matching, whole-equation search queries, nested-span merging, and cycle-breaking heuristics in `_prune_graph`. `[CODE]`
- **I-15** — Paper line 8 stops when `|context| ≤ |Q̂|`; the code uses `<`. The paper's version would never link the first reasoning step to the question — likely a typo in the paper. `[PAPER]` `[CODE]` `[INFER]`
- **I-18** — Conclusion: the paper's algorithm as written under-connects, and the code over-connects; neither meets the working definition of a valid causal graph. The paper's extrinsic validation (LLMs favour CCGraph paths) shows the graphs carry signal, not that individual edges are correct. `[INFER]` from I-11…I-13

### 5.5 Ground truth availability
- **I-16** — No released, human-verified, number-level causal graphs exist for GSM8K or MATH500. Closest: Tan (2023) hand-built graphs for 27 GSM8K problems (20 in our set), never released; PERL (Mukherjee et al. 2025) step-level premise links on 77 of our GSM8K + 9 MATH500 problems, generated by o1-preview. `[EXT]` research report
- **I-17** — A **silver** (machine-made, mostly right) reference can be derived from GSM8K `<<…>>` tags: 1/4,282 arithmetically wrong, but 16% of operands untraceable (number words, implicit constants). Precision against it is fair only on the **529** test problems with every operand traced; recall is fair on all. `[EXT]` `[INFER]`

### 5.6 Dataflow tracer
- **I-19** — KisMATH node ids are character spans, but question spans index the question and reasoning spans index the solution, so two different nodes can get the same id and silently merge (robe: question `2` and result `1` are both `(13, 14)` in the raw human text). Detectable collisions: 0 in the published o3 graphs, 1 in our old human graphs (#612) — a lower bound, since same-label merges are invisible. The dataflow tracer prefixes question ids with `q`. `[RUN]` `[CODE]`
- **I-20** — On the fixed 50-problem set the dataflow tracer gives 10.3 nodes / 10.0 edges per graph vs 10.3 / 23.5 for the KisMATH tracer on the same problems; 4 answer-only (old: 6); 501 edges = 430 exact, 55 ambiguous, 7 inferred, 9 implicit; 20 operands unresolved in 15 problems (reported, never guessed). The 4 hand-checked graphs match exactly. `[RUN]` `dataflow_tracer.py`
- **I-21** — Remaining errors concentrate in `ambiguous` edges, where the same value exists in two places (e.g. #493: result `$2.00` chosen over "2 packs"; `$4.00` vs "4 to a pack"). Telling them apart needs the surrounding words (units/nouns), not values. `[RUN]` `[INFER]`
- **I-22** — First 50 rows of the `openai/gsm8k` test split (rows 0–49; 3 overlap the fixed test set, 37 have o3 graphs): 10.0 nodes / 9.8 edges per graph; 492 edges = 442 exact, 45 ambiguous, 2 inferred, 3 implicit; 15 operands unresolved in 14 problems; 4 answer-only — #13, #24 algebra (P-11), #14, #43 unannotated final lines the plain-equation pass rejects (P-12). Similar numbers to the fixed set (I-20), so I-20 was not a lucky sample. `[RUN]` `outputs/gsm8k_test_first50_dataflow.json`

## 6. Problems

| ID | Problem | Status | Resolution / link |
|---|---|---|---|
| P-01 | Visible arithmetic left beside rewritten formula when units sit inside it (`78 * 2 kgs = …`); `$` left outside formulas; wrong start in `100+100+…` | fixed | M-03 |
| P-02 | Unannotated final steps (`5 seconds x 7 bottles = 35`) → answer-only graphs (78/991) | mitigated (50/991) | M-04; remainder is I-04 |
| P-03 | Viewer showed `â†’`, `Â·`: page had no charset and `http.server` sends none; 265 LaTeX fractions unconverted | fixed | M-05 |
| P-04 | Rewritten formulas drop units (`78 \times 2=156`) | wontfix (by design) | Needed so sympy can parse |
| P-05 | KisMATH `requirements.txt` misses `networkx`, `sympy`, `antlr4-python3-runtime==4.11`, `matplotlib` | open | Documented in README |
| P-06 | Code is slow on some o3 traces (12/300 exceed 10 s): unmemoised recursion × sympy `simplify` on all sub-expression pairs | open | A-05 |
| P-07 | Graphs over-connected (both human and o3) | mitigated (human) | Human: fixed by M-07 (I-20). o3: open (out of scope, D-15) |
| P-08 | Implicit constant misfired: `7` in #1035 (really 8 bottles − 1) taken as "7 days" | fixed | M-08: constants need a matching unit word |
| P-09 | Value coincidences pick the wrong source (#493) | open | Flagged `ambiguous`; I-21 |
| P-10 | Repeated question values ("2 subs … 2 bags … 2 cookies") all mapped to the first `2` (#137) | fixed | M-09 |
| P-11 | Answer-only graphs where the answer is a count of steps (#593 "three days") or algebra (#1047, #1084) or an unannotated mixed number (#350) | open | Out of reach for arithmetic tracing; unresolved answer reported |
| P-12 | Unannotated last lines not parsed: `12/20 x 100% = 60%` (#14: `x` as times, `%` operand) and `60g * 4/5 = 240g/5 = 48` (#43: unit glued to number, chained `=`) | open | Answer left unresolved; fix in `annotations.PLAIN_EQUATION`/`_evaluate` |

## 7. Decisions

| ID | Date | Question | Decision | By |
|---|---|---|---|---|
| D-01 | 2026-12-02 | Where does `human_reasoning/src` live? | Inside the KisMATH repo (`workdir/KisMATH/human_reasoning`) because it imports KisMATH modules | default (agent) |
| D-02 | 2026-12-02 | Reuse or rewrite the extractor? | Reuse `TracerGSM8K.trace` unchanged; adapt input text instead (subclass `HumanTracerGSM8K`) | user asked to reuse code |
| D-03 | 2026-12-02 | Output format? | Same schema as KisMATH `gsm8k_graph.json` + `source`, `n_formulas` | default (agent) |
| D-04 | 2026-12-02 | Convert unannotated arithmetic? | Only when the left side evaluates to the stated result | default (agent) |
| D-05 | 2026-12-02 | Where do o3 traces come from? | HF `espressovi/KisMATH` `GSM8K/graph.json` (repo `outputs/` is empty) | — (only source) |
| D-06 | 2026-12-02 | How to visualise the comparison? | Interactive HTML viewer | user request |
| D-07 | 2026-12-02 | Publish as claude.ai artifact? | **No.** Prefer localhost or SVG files; ask before any publish. The already-published private artifact is kept unless the user asks to delete it | decided (user) |
| D-08 | 2026-12-02 | What goes in git? | Ignore caches, venvs, `.env`, `graphify-out/`, generated viewer data, `human_reasoning/outputs/*` | user request; contents default (agent) |
| D-09 | 2026-12-02 | Keep the paper PDF in git? | No — `paper/` gitignored | decided (user) |
| D-10 | 2026-12-02 | Keep research notes/reports in git? | No — `reports/`, `research_notes/` gitignored | default (agent) |
| D-11 | 2026-12-02 | What does "the graph works" mean? | A good causal graph: edges = values actually used (precision and recall at number level) | decided (user) |
| D-12 | 2026-12-02 | How big should comparison runs be? | 10 problems first; extend to 50 only if they look right | decided (user) |
| D-13 | 2026-12-02 | Nodes per calculation in the new tracer? | Separate left-side and result nodes (`2/2`, `1`) joined by an edge — keeps KisMATH's path tools usable | decided (user) |
| D-14 | 2026-12-02 | Where to build the fixed tracer? | New file in `human_reasoning/src/`; KisMATH code untouched | decided (user) |
| D-15 | 2026-12-02 | Scope of the fixed tracer and evaluation? | Human traces only; a fixed test set of 50 problems instead of the whole dataset | decided (user) |

## 8. Design modifications

| ID | Date | Change | Where | Effect |
|---|---|---|---|---|
| M-01 | 2026-12-02 | `<<expr=res>>` → `$expr=res$`; `*`→`\times`, `.5`→`0.5`, `%`→`/100`; currency `$`→`\$` | `src/annotations.py` | Human text readable by unchanged tracer |
| M-02 | 2026-12-02 | `kismath_bridge.py`: chdir + `sys.path` shim to import KisMATH modules | `src/kismath_bridge.py` | Reuse without modifying KisMATH |
| M-03 | 2026-12-02 | Find visible left side by the expression's first operand, walk back over repeated copies, keep a leading `$` | `src/annotations.py` `_visible_lhs_start` | Fixes P-01 |
| M-04 | 2026-12-02 | Convert unannotated `a op b = c` only if it evaluates correctly | `src/annotations.py` `convert_plain_equations` | 78 → 50 answer-only |
| M-05 | 2026-12-02 | `<meta charset="utf-8">`; LaTeX prettifier handles `\frac12`, `\frac1{15}`, `\text{}` inside fractions, `\&` | `viz/index.html` | Fixes P-03; 0 unconverted LaTeX in 983 problems |
| M-06 | 2026-12-02 | **Superseded by M-07 for human text; untested for o3:** "directional" extractor — result ← its left side; each operand ← nearest earlier node with equal value; answer ← nearest equal result; compare operands by written numbers, not sympy sub-trees | scratchpad `directional.py` (A-06) | Expected to remove I-08…I-10 edges; to be measured (A-01) |
| M-07 | 2026-12-02 | **Dataflow tracer** (human only): reads `<<expr=res>>` natively, keeps human text; nodes = question numbers/words, left side, result, implicit constants; each operand gets ONE source (nearest earlier result → question digits → question words incl. `half`→÷2, `one-fifth`→÷5 → unit constant → unresolved); left side → result edge; answer ← equal result, else round/×100/÷100 (`implicit`); confidence on every edge; `q`-prefixed question ids (I-19) | `src/dataflow_tracer.py` | I-20 |
| M-08 | 2026-12-02 | Implicit constants (60, 24, 7, 12, 100, …) only when a matching unit word is in the problem | `src/dataflow_tracer.py` | Fixes P-08 |
| M-09 | 2026-12-02 | Repeated question values are used up in question order | `src/dataflow_tracer.py` `resolve` | Fixes P-10 |
| M-10 | 2026-12-02 | Plain-equation regex accepts leading-dot decimals (`.20*20 = 4`) | `src/annotations.py` `_NUM` | Also affects `human_graphs.py` on re-run |
| M-11 | 2026-12-02 | Viewer shows dataflow graphs: `export_comparison.py --dataflow` adds `record.dataflow` (edges `[u, v, confidence]`, `report`); human column gets a Dataflow / KisMATH tracer toggle (default dataflow) on the 50 test problems; "Test set (dataflow)" filter; ambiguous edges dashed orange, inferred/implicit dotted; constants dashed boxes; unresolved operands listed; mean-edges metric for the test set | `src/export_comparison.py`, `viz/index.html` | Lets P-09 cases be inspected by eye |
| M-12 | 2026-12-02 | Viewer bug fix: `#p<id>` links were ignored because the hash was rewritten before being read | `viz/index.html` boot | Deep links work |
| M-13 | 2026-12-02 | `dataflow_tracer.py --gsm8k-first N [--split test] --kismath-format`: traces the first N rows of `openai/gsm8k`; output has exactly KisMATH `graph.json` record fields (`unique_id` = row index, `ground_truth`, `question`, `reasoning`, `model_answer`, `graph` in networkx adjacency format, nodes/edges carry extra `role`/`kind`/`confidence`); tracer reports go to `<output>.report.json` | `src/dataflow_tracer.py` | I-22 |

## 9. Action items

| ID | Action | Status | Notes |
|---|---|---|---|
| A-01 | Run M-06 vs code vs published on 10 problems; if sensible, 50 | done (human, as M-07) | I-20; o3 out of scope (D-15) |
| A-02 | Build silver reference graphs from GSM8K `<<…>>` tags; report precision on the 529 fully traced problems, recall on all | proposed | I-17 |
| A-03 | Check overlap of GSM-Symbolic's 100 templates with our 991 problems; check CC-BY-NC-ND implications | proposed | research report A2 |
| A-04 | Hand-annotate a gold set, starting with the 20 Tan (2023) problems in our set; two annotators, report agreement | proposed | I-16 |
| A-05 | Speed up the tracer (memoise expansion, cheaper match) | proposed | P-06 |
| A-06 | Move experiment scripts from the scratchpad into `human_reasoning/experiments/` | proposed | Scratchpad may be cleared |
| A-07 | Static SVG exports of human vs o3 graphs | proposed | Offered after D-07 |
| A-08 | Implement format-specific readers in KisMATH (GSM8K `<<…>>` native, plain-arithmetic parser) so human text needs no rewrite | done for human text (M-07, outside KisMATH per D-14) | Keeps units (P-04) |
| A-09 | Decide whether to delete the published artifact (`claude.ai/artifact/6owtxUG6KsPRCoVbNUKX7j`) or update it | proposed | Only on user request (D-07) |
| A-10 | Use surrounding words (nouns/units after numbers) to break `ambiguous` value ties | proposed | P-09, I-21 |
| A-11 | Show dataflow graphs in the viewer | done | M-11; `http://127.0.0.1:8777/#p493` |
| A-12 | Accept `x` as times, `%` operands, unit-suffixed numbers (`60g`) and chained `=` in unannotated equations | proposed | P-12 |

## 10. Worked example: robe problem (GSM8K test #1)

**Question:** "A robe takes **2** bolts of blue fiber and **half** that much white fiber. How many bolts in total does it take?" — answer 3.

| | o3 trace | Human solution (after M-01) |
|---|---|---|
| Text | `$2$` · `$\frac{1}{2}\times 2 = 1$` · `$2 + 1 = 3$` | `$2/2=1$` · `$2+1=3$` |
| Nodes / edges (code) | 8 / 20 `[RUN]` | 7 / 14 `[RUN]` (edge list verified against `viz/data.json`) |
| Correct graph | ≈8 edges | 7 edges |

**Correct human graph (7 edges):** `Q:2→2/2`, `Q:½→2/2`, `2/2→1`, `Q:2→2+1`, `1→2+1`, `2+1→3`, `3→answer`.
**Code's human graph (14 edges):** `{2/2, 1, Q:2, Q:½}` → both `2+1` and `3`; `{Q:2, Q:½}` → both `2/2` and `1`; `2+1→answer`; `3→answer`.
**Errors explained:** missing `2/2→1`, `2+1→3` (I-08); shortcuts `Q:2→3`, `Q:½→2+1` (I-09); `Q:½→1` only via sympy's internal `1·2⁻¹` (I-10); `Q:½→2/2` is right only by coincidence (the human wrote "half" as `/2`). The silver reference (I-17) would also mis-attribute the second `2` in `2/2` to the question's `2` instead of "half".

## 11. Glossary

| Term | Meaning here |
|---|---|
| CCGraph | KisMATH's Causal CoT Graph: nodes = numbers/expressions (question, reasoning, answer); edge u→v = v depends on u |
| Node / term | A span of text parsed as one math expression; an equation `a = b` gives two terms |
| R path | One question → answer path in a CCGraph; KisMATH keeps the k longest (k=5 for GSM8K) |
| Answer-only graph | Pruning left only the answer node: no path back to any question number |
| Shortcut edge | Edge that skips the intermediate step that actually carries the value |
| Silver / gold reference | Answer key made by a program (mostly right, incomplete) vs checked by people |
| Precision / recall | Share of drawn edges that are real / share of real edges that were drawn |
| sympy `postorder_traversal` | Lists every sub-expression of a parsed formula, including internal forms like `2⁻¹` |

## 12. References

- Saha et al. (2026). *KisMATH: Do LLMs Have Knowledge of Implicit Structures in Mathematical Reasoning?* TACL 14:1308–1328. https://aclanthology.org/2026.tacl-1.59/ · data https://huggingface.co/datasets/espressovi/KisMATH
- Cobbe et al. (2021). *Training Verifiers to Solve Math Word Problems* (GSM8K). https://arxiv.org/abs/2110.14168 · https://huggingface.co/datasets/openai/gsm8k
- Tan (2023). *Causal Abstraction for Chain-of-Thought Reasoning in Arithmetic Word Problems.* BlackboxNLP 2023.
- Mukherjee et al. (2025). *Premise-Augmented Reasoning Chains* (PARC/PERL). ICML 2025. https://github.com/SagnikMukherjee/PARC
- Mirzadeh et al. (2024). *GSM-Symbolic.* https://github.com/apple/ml-gsm-symbolic
- Full dataset survey: `reports/GSM8K MATH causal graph datasets.md`
