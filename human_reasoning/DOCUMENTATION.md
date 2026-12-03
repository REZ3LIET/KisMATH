---
title: "human_reasoning — project log: CCGraphs for human GSM8K solutions and the KisMATH extractor"
level: low                 # low = one component; high = whole benchmark
component: KisMATH
created: 2026-12-02
updated: 2026-12-03
status: active            # active | paused | done
scope: "Build KisMATH-style causal graphs (CCGraphs) from GSM8K human solutions, compare them with KisMATH's o3 graphs, and judge whether the extraction algorithm produces valid causal graphs."
repo_root: KisMATH repo root   # in the Meta-Reasoning workspace: Benchmark/src/KisMATH. All paths below are relative to it
parent_log: "Benchmark/DOCUMENTATION.md (outside this repo)"
format: "Issue-record format; template in §1. Canonical spec: Benchmark/DOCUMENTATION_FORMAT.md (outside this repo)"
companion_files:
  readme: human_reasoning/README.md
  guidance: human_reasoning/GUIDANCE.md
  changelog: CHANGELOG.md
  code: human_reasoning/src/
  tests: human_reasoning/tests/
  viewer: human_reasoning/viz/index.html
  research_report: "reports/GSM8K MATH causal graph datasets.md"   # gitignored; not present in the workspace copy (checked 2026-12-03)
  research_notes: "research_notes/GSM8K MATH causal graph datasets/" # gitignored; not present
  paper_pdf: paper/2026.tacl-1.59.pdf                                # gitignored; not present
id_counters:           # next free number per prefix; bump when you add an entry
  E: 23
  I: 24
  P: 16
  T: 12
  D: 18
  M: 14
  A: 13
  G: 8          # goals live in GUIDANCE.md
  GC: 6
open_issues: [P-05, P-06, P-07, P-09, P-11, P-12, P-14, P-15]
next_actions: [A-02, A-10, A-12, A-05, A-06]
guidance: human_reasoning/GUIDANCE.md   # active goals: G-02, G-03
---

# human_reasoning — project log

## 0. Agent brief (read first)

- **What exists:** two tracers for **human** GSM8K solutions:
  - `human_graphs.py` rewrites the text and runs KisMATH's own extractor (P-13). It inherits KisMATH's over-connected graphs (P-07).
  - `dataflow_tracer.py` is the precise tracer (M-07). It gives each operand one source and labels each edge with a confidence.
- **What works:** on the fixed 50-problem test set, the dataflow tracer gives 10.0 edges/graph vs 23.5 for the KisMATH extractor. All 4 hand-checked graphs pass (T-06, re-run 2026-12-03). Output uses KisMATH's `graph.json` schema (P-07 **output**).
- **Open, most important:**
  - value coincidences pick the wrong source (P-09);
  - no gold reference to measure edge correctness (P-15);
  - unannotated last lines are not read (P-12);
  - algebra and counting answers cannot be traced (P-11).
- **Out of scope:** fixing o3 graphs (D-15).
- **Main conclusion so far:** the paper's algorithm, as written, under-connects; the KisMATH code over-connects (I-18).
- **Goals:** [GUIDANCE.md](GUIDANCE.md). Active: G-02 precise human graphs, G-03 measure edge correctness. Every task should serve a goal there.
- **Start here:** §2 Issues (open ones are listed in the front matter); commands in §8.
- **Do not:** modify upstream KisMATH files (D-14, CHANGELOG); `git commit`/`push`; publish artifacts without asking (D-07).
- **Environment note (2026-12-03):** a fresh container needs `pip install toml networkx sympy "antlr4-python3-runtime==4.11" jinja2 pytest` before the tests run (P-05).

## 1. Rules

**Audience.** Primary: LLM/coding agents that need the current state before acting. Secondary: people reading the project history.

**Goal of this file.** For each issue, record the problem, its cause, the decisions, the tests run to understand or fix it, the solution chosen, and what the output looks like now.

**Issue record template** (all fields required; write `none` / `none yet` if empty):
```markdown
### P-nn · <title> · status: open | mitigated | fixed | wontfix
- **problem:** symptom + example (input → wrong output) [evidence]
- **cause:** root cause, file:line [evidence]
- **decisions:** D-nn …
- **tests:** T-nn …
- **solution:** M-nn …
- **output:** what the output looks like now; before → after numbers
- **remaining:** … → A-nn
- **links:** I-nn, E-nn
```
**Goal record** (in GUIDANCE.md): `### G-nn · <goal> · status: proposed | active | achieved | dropped`, with fields **goal**, **serves**, **why**, **done when**, **progress**, **set by**, **links**.
**Guidance-change record** (§9 here): `### GC-nn · <date> · G-nn · added | achieved | dropped | changed`, with fields **change**, **explanation** (achieved → how; dropped → why; added → why and what; changed → old → new and why), **by**. Each one also gets a `### Goals` line in `CHANGELOG.md` (Added / Completed / Dropped / Changed).
**Test record template:** `### T-nn · <title> · result: pass | fail | partial | stopped | info`, with fields **purpose**, **command**, **input**, **expected**, **result**, **links**.

**Evidence labels:** `[RUN]` executed and observed · `[CODE]` read in source (file:line) · `[PAPER]` KisMATH paper (section/page) · `[USER]` said by the user · `[EXT]` external research (see research report) · `[INFER]` our reasoning, not measured.

**Statuses.**
- Issues: `open` · `mitigated` · `fixed` · `wontfix`.
- Tests: `pass` · `fail` · `partial` · `stopped` · `info`.
- Actions: `proposed` · `in progress` · `done` · `blocked` · `dropped`.
- Decisions: `decided (user)` · `default (agent)`. Agent defaults are open to change by the user.
- Goals: `proposed` · `active` · `achieved` · `dropped`. An agent may mark a goal achieved (with evidence) or propose a new one. Only the user makes a goal active or drops it.

**Update protocol (for agents).**
1. Put every change under an issue record (§2); add one if none fits. Add a test record (§3) for every check run, including failed and stopped runs.
2. Append; do not rewrite history. If an entry is wrong, add a new one and mark the old one `superseded by X-nn`. Never delete or reuse an ID.
3. Take the next number from `id_counters` and increment it. Update `updated:`, `open_issues`, `next_actions` and §0.
4. Dates are absolute (YYYY-MM-DD).
5. Ask the user design questions in chat; record the answers in §4.
6. Record every change in `CHANGELOG.md` (repo root). Add a one-line entry to `Benchmark/CHANGELOG.md` and update `Benchmark/DOCUMENTATION.md` (the issue index) when an issue opens or changes status.
7. If a change moves a goal (achieved / dropped / added / changed), update GUIDANCE.md, add a GC record (§9) and a `### Goals` changelog line.
8. **User preferences that bind agents:** never `git commit`/`push` (the user commits). Do not publish claude.ai artifacts without asking; use localhost or SVG files (D-07).

**Context.**
- **KisMATH** (Saha et al., TACL 2026, [paper](https://aclanthology.org/2026.tacl-1.59/)) extracts **CCGraphs** from **o3** chain-of-thought traces on GSM8K, MATH500 and AIME. A CCGraph is a directed acyclic graph. Its nodes are numbers or expressions in a math solution. An edge means "this value was used to compute that value".
- **This project** runs KisMATH's extractor on the **human-written solutions** in `openai/gsm8k`, compares the result with KisMATH's o3 graphs, and checks whether the extractor (and the algorithm in the paper) produces *valid* causal graphs.
- **"Valid" / "good" causal graph (working definition, D-11):** an edge u → v exists if and only if the value of u is actually used to compute v. Measured as **precision** (share of drawn edges that are real) and **recall** (share of real edges that were drawn).

## 2. Issues

### P-13 · KisMATH's extractor cannot read human GSM8K solutions · status: fixed
- **problem:** GSM8K writes calculations as `<<expr=result>>` notes in plain prose. KisMATH's extractor expects o3-style text with all math in `$…$` and the answer passed in. `[CODE]`
- **cause:** only the input layer of `TracerGSM8K` (`__call__`, `_preprocess`, `_get_formulas`, `_strip_context`, `_filter`) assumes o3's format, which the o3 prompt `templates/gsm8k/system.txt` enforces. The graph builder itself accepts any `$…$` text (I-01, I-02). `[CODE]` `utils/ParseGSM8K.py:25-50,148-182,214`
- **decisions:** D-01 code lives inside the KisMATH repo; D-02 reuse `TracerGSM8K.trace` unchanged and adapt the input text instead; D-03 output uses KisMATH's schema plus `source`, `n_formulas`; D-05 o3 graphs come from HF `espressovi/KisMATH`.
- **tests:** T-01 full run on 991 problems → 0 failures; T-02 KisMATH `Paths` reads the output → 940/991 have ≥ 1 path.
- **solution:** M-01 rewrite `<<expr=res>>` → `$expr=res$` (`src/annotations.py`); M-02 import shim (`src/kismath_bridge.py`).
- **output:** `Solomon had 20+50 = <<20+50=70>>70 marbles.` → `Solomon had $20+50=70$ marbles.` File `human_reasoning/outputs/gsm8k_kismath_human_graph.json`, keyed by GSM8K row index, same schema as `outputs/graph/gsm8k_graph.json` plus `source: "human"`, `n_formulas`. Failures go to `.failures.json`.
- **remaining:** the rewrite drops units (P-04). Graphs are over-connected (P-07).
- **links:** I-01, I-02, I-03, I-05, E-02, E-03, E-04

### P-01 · Rewrite leaves visible arithmetic and stray `$` · status: fixed
- **problem:** visible arithmetic was left beside the rewritten formula when units sat inside it (`78 * 2 kgs = …`); `$` was left outside formulas; `100+100+…` started at the wrong place. `[RUN]`
- **cause:** the visible left side was located by text position, not by the expression's first operand. `[CODE]` `src/annotations.py`
- **decisions:** none
- **tests:** T-01 (re-run after the fix).
- **solution:** M-03 find the visible left side by the expression's first operand, walk back over repeated copies, keep a leading `$` (`_visible_lhs_start`).
- **output:** `78 * 2 kgs = <<78*2=156>>156` → `$78 \times 2=156$`, with no leftover text.
- **remaining:** units are dropped (P-04).
- **links:** E-03

### P-02 · Unannotated final steps give answer-only graphs · status: mitigated
- **problem:** steps written without a `<<…>>` note (`5 seconds x 7 bottles = 35`) were not converted, so 78/991 graphs contained only the answer node. `[RUN]`
- **cause:** GSM8K's calculator notes were added by a program plus a fine-tuned model that "not uncommonly" skips lines (I-03). `[EXT]`
- **decisions:** D-04 convert unannotated arithmetic only when the left side evaluates to the stated result.
- **tests:** T-01 78 → 50 answer-only on 991 problems; 200 train problems → 11 answer-only.
- **solution:** M-04 `convert_plain_equations` in `src/annotations.py`; M-10 also accepts leading-dot decimals.
- **output:** 50/991 (≈ 5%) answer-only graphs.
- **remaining:** the 50 are rounding written in words, unit changes (dollars → cents) and algebra (I-04) → P-11, P-12.
- **links:** I-04, E-03, E-04

### P-03 · Viewer shows garbled characters and raw LaTeX · status: fixed
- **problem:** the viewer showed `â†’`, `Â·`, and 265 unconverted LaTeX fractions. `[RUN]`
- **cause:** the page had no charset, and `python -m http.server` sends none. The LaTeX prettifier missed `\frac12`, `\frac1{15}`, `\text{}` inside fractions, and `\&`. `[CODE]`
- **decisions:** D-06 use an interactive HTML viewer; D-07 serve it on localhost, not as an artifact.
- **tests:** manual check on localhost:8777 (E-07).
- **solution:** M-05 `<meta charset="utf-8">` and an extended prettifier in `viz/index.html`.
- **output:** 0 unconverted LaTeX across 983 problems.
- **remaining:** none
- **links:** E-06, E-07

### P-04 · Rewritten formulas drop units · status: wontfix
- **problem:** `78 * 2 kgs = 156` becomes `$78 \times 2=156$`. `[RUN]`
- **cause:** the rewrite uses the annotation's expression so that sympy can parse it.
- **decisions:** keep as is in `human_graphs.py`, because sympy needs it.
- **tests:** none
- **solution:** none in `human_graphs.py`. The dataflow tracer (M-07) reads `<<…>>` natively and keeps the human text with units (A-08).
- **output:** dataflow `reasoning` field: `It takes 2/2=1 bolt of white fiber …` (units kept; T-11).
- **remaining:** none
- **links:** A-08

### P-05 · KisMATH `requirements.txt` is incomplete · status: open
- **problem:** `networkx`, `sympy`, `antlr4-python3-runtime==4.11` and `matplotlib` are imported but not listed. On 2026-12-03 in a fresh container, `pytest human_reasoning/tests` failed at collection with `ModuleNotFoundError: networkx`, then `jinja2`. `[RUN]`
- **cause:** upstream omission. Upstream files are not modified (D-14).
- **decisions:** document the missing packages instead of editing upstream `requirements.txt`.
- **tests:** T-06 re-run (2026-12-03): passes after installing the packages.
- **solution:** none yet. The install line is in `human_reasoning/README.md` and §8.
- **output:** n/a
- **remaining:** optionally add `human_reasoning/requirements.txt`.
- **links:** E-22

### P-06 · KisMATH extractor is slow on some o3 traces · status: open
- **problem:** 12 of 300 sampled o3 traces exceed 10 s; the first full 983-problem attempt timed out. `[RUN]`
- **cause:** unmemoised recursion × sympy `simplify` on all sub-expression pairs. `[CODE]` `utils/ParseGSM8K.py:67-100`
- **decisions:** none
- **tests:** T-04.
- **solution:** none yet
- **output:** n/a
- **remaining:** → A-05
- **links:** E-12

### P-07 · Graphs are over-connected (shortcut and duplicate edges) · status: mitigated (human fixed; o3 open, out of scope)
- **problem:** robe problem (#1): the human graph has 14 edges where 7 are correct; o3 has 20 vs ≈ 8 (§11). Medians over 983 problems: human 22 edges, o3 33 (I-06). `[RUN]`
- **cause:** three code behaviours, none described in the paper (I-14):
  - (a) `_node_expansion` recurses on **all sides** of the matched equation, so both sides of `a = b` get the same parents and no edge joins them (I-08, `ParseGSM8K.py:67-85`);
  - (b) it links **every** earlier matching term, not the nearest producer, and `_prune_graph` never removes these shortcuts (I-09, `:67-85, :184-212`);
  - (c) `_match` compares all sympy sub-expressions, and `a/b` is stored as `a·b⁻¹`, so `½` matches anything containing `1` or `2` (I-10, `:87-100`).

  The paper's own algorithm, taken literally, under-connects instead (I-11…I-13, I-15, I-18). `[CODE]` `[RUN]` `[PAPER]`
- **decisions:**
  - D-11 "good graph" = edges are values actually used (precision/recall).
  - D-12 test on 10 problems, then 50.
  - D-13 separate left-side and result nodes joined by an edge.
  - D-14 new file, KisMATH untouched.
  - D-15 human traces only, fixed 50-problem test set.
- **tests:**
  - T-04 code reproduces published o3 graphs (288/300); the paper-literal variant breaks (267/300 answer-only).
  - T-05 "directional" prototype, stopped by the user.
  - T-06 4 hand-checked graphs, pass.
  - T-07 test set 10 → 50: 23.5 → 10.0 edges/graph.
  - T-08 first 50 GSM8K rows: 9.8 edges/graph.
  - T-10 robe walkthrough.
  - T-11 robe output in KisMATH format.
- **solution:** M-07 **dataflow tracer** (`src/dataflow_tracer.py`). Each operand gets ONE source: nearest earlier result → question digits → question words → unit constant → left unresolved. A left side → result `equals` edge. Every edge has a `confidence`. Supersedes M-06.
- **output:** `python human_reasoning/src/dataflow_tracer.py --limit 1 --kismath-format --output robe.json` (T-11) gives exactly the 7 correct edges for #1. The record has KisMATH's fields (`unique_id`, `ground_truth`, `question`, `reasoning`, `model_answer`, `graph` in networkx adjacency format). Nodes carry `role`; edges carry `kind` + `confidence`:
  ```
  q(13, 14) "2"    -operand/exact->    (9, 12) "2/2",  (68, 71) "2+1"
  q(39, 43) "half" -operand/inferred-> (9, 12) "2/2"
  (9, 12) "2/2"    -equals/exact->     (13, 14) "1"
  (13, 14) "1"     -operand/exact->    (68, 71) "2+1"
  (68, 71) "2+1"   -equals/exact->     (72, 73) "3"
  (72, 73) "3"     -answer/exact->     answer "3"
  ```
  Report file `robe.report.json`: `{"1": {"unresolved": [], "ambiguous": 0, "inferred": 1, "implicit": 0, "answer_only": false}}`.

  Test set (50): 10.3 nodes / 10.0 edges per graph, vs 10.3 / 23.5 for the KisMATH tracer. 4 answer-only (was 6). 501 edges = 430 exact, 55 ambiguous, 7 inferred, 9 implicit (I-20).
- **remaining:** o3 graphs unchanged (D-15); value coincidences P-09; algebra P-11; unannotated last lines P-12; no gold reference P-15.
- **links:** I-06…I-15, I-18, I-20, I-22, E-09, E-11, E-12, E-13, E-15…E-20, §11

### P-14 · Node-id collisions merge question and reasoning nodes · status: mitigated
- **problem:** robe: question `2` and result `1` both get id `(13, 14)` in the raw human text and silently merge. `[RUN]`
- **cause:** KisMATH node ids are character spans, but question spans index the question and reasoning spans index the solution. `[CODE]`
- **decisions:** none
- **tests:** T-06 (collision found and fixed while making the hand-checked tests pass, E-17). Count: 0 detectable in published o3 graphs, 1 in old human graphs (#612). This is a lower bound, since merges with the same label are invisible (I-19).
- **solution:** M-07 prefixes question ids with `q` in the dataflow tracer.
- **output:** robe: `q(13, 14)` = question "2", `(13, 14)` = result "1" (T-11).
- **remaining:** `human_graphs.py` and upstream o3 graphs still use the colliding ids.
- **links:** I-19, E-17

### P-08 · Implicit constant misfires · status: fixed
- **problem:** #1035: the `7` (really 8 bottles − 1) was taken as "7 days". `[RUN]`
- **cause:** implicit unit constants were allowed without evidence in the text.
- **decisions:** none
- **tests:** T-07.
- **solution:** M-08 a constant (60, 24, 7, 12, 100, …) is used only if a matching unit word is in the problem.
- **output:** #1035 `7` no longer linked to a `const:7` node.
- **remaining:** none
- **links:** E-18

### P-09 · Value coincidences pick the wrong source · status: open
- **problem:** #493: the result `$2.00` is chosen over "2 packs", and `$4.00` over "4 to a pack". `[RUN]`
- **cause:** sources are matched by value only; the same value appears in two places (I-21). `[INFER]`
- **decisions:** none
- **tests:** T-07: 55/501 edges flagged `ambiguous`.
- **solution:** none yet. Mitigation: these edges are flagged `ambiguous` and drawn dashed orange in the viewer (M-11).
- **output:** edges with `confidence: "ambiguous"`.
- **remaining:** use surrounding words (nouns/units) to break ties → A-10
- **links:** I-21, M-11

### P-10 · Repeated question values all map to the first occurrence · status: fixed
- **problem:** #137 "2 subs … 2 bags … 2 cookies": every `2` mapped to the first one. `[RUN]`
- **cause:** the question-number lookup did not consume values once used.
- **decisions:** none
- **tests:** T-07.
- **solution:** M-09 repeated question values are used up in question order (`resolve`).
- **output:** each `2` in #137 links to its own question span.
- **remaining:** none
- **links:** E-18

### P-11 · Answers from algebra or step counts cannot be traced · status: open
- **problem:** answer-only graphs for #593 ("three days", a count of steps), #1047 and #1084 (algebra), #350 (unannotated mixed number); #13 and #24 in the first-50 rows. `[RUN]`
- **cause:** the answer is not the result of any written arithmetic. `[INFER]`
- **decisions:** none
- **tests:** T-07, T-08.
- **solution:** none yet. The unresolved answer is reported, not guessed.
- **output:** `answer_only: true` in `<output>.report.json`.
- **remaining:** out of reach for arithmetic tracing.
- **links:** I-04, I-22

### P-12 · Unannotated last lines are not parsed · status: open
- **problem:** #14 `12/20 x 100% = 60%` (`x` as times, `%` operand) and #43 `60g * 4/5 = 240g/5 = 48` (unit attached to the number, chained `=`) are rejected, so the answer is left unresolved. `[RUN]`
- **cause:** `annotations.PLAIN_EQUATION` / `_evaluate` do not accept these forms. `[CODE]`
- **decisions:** none
- **tests:** T-08.
- **solution:** none yet
- **output:** answer-only graphs for #14, #43.
- **remaining:** → A-12
- **links:** I-22, E-20

### P-15 · No gold reference to measure edge correctness · status: open
- **problem:** precision/recall (D-11) cannot be measured without reference graphs. `[INFER]`
- **cause:** no released, human-verified, number-level causal graphs exist for GSM8K or MATH500 (I-16). `[EXT]`
- **decisions:** D-11 metric definition.
- **tests:** T-06 covers 4 hand-checked graphs only.
- **solution:** none yet. Options: a silver reference from GSM8K `<<…>>` notes (I-17), or a hand-annotated gold set.
- **output:** n/a
- **remaining:** → A-02, A-03, A-04
- **links:** I-16, I-17, E-14

## 3. Tests

### T-01 · Full human_graphs.py run · result: pass
- **purpose:** does the KisMATH extractor run on human text, and how many graphs are answer-only? (P-13, P-01, P-02)
- **command:** `python human_reasoning/src/human_graphs.py --source kismath`; also `--split train --limit 200`
- **input:** KisMATH's 991-problem GSM8K sample; 200 train problems from HF
- **expected:** no failures; few answer-only graphs
- **result:** 0 failures. 78 answer-only → 50 after M-03/M-04. Train: 11/200 answer-only. `[RUN]` 2026-12-02
- **links:** E-03, E-04, I-04

### T-02 · KisMATH `Paths` reads human graphs · result: pass
- **purpose:** is the output schema-compatible with KisMATH's tools? (P-13)
- **command:** `src/Graph.py` `Paths.create_paths` on the human output (exact script not recorded)
- **input:** `human_reasoning/outputs/gsm8k_kismath_human_graph.json` (991)
- **expected:** paths found
- **result:** 940/991 have ≥ 1 path. `[RUN]` 2026-12-02
- **links:** I-05

### T-03 · Human vs o3 graph statistics · result: info
- **purpose:** how do human and o3 graphs differ? (P-07)
- **command:** statistics over `viz/data.json` built by `python human_reasoning/src/export_comparison.py` (stats script not recorded)
- **input:** 983 problems with both graphs
- **expected:** exploratory
- **result:** medians human vs o3: 218 vs 245 chars; 11 vs 13 nodes; 22 vs 33 edges; longest chain 4 vs 5; answer-only 50 vs 0. `[RUN]` 2026-12-02
- **links:** I-06, I-07, E-05

### T-04 · Code vs published vs paper-literal extractor · result: info
- **purpose:** does the published dataset come from the code or from the paper's Algorithm 1? (P-07, P-06)
- **command:** `script: paper_vs_impl.py` (session scratchpad; may be lost → A-06)
- **input:** 300 sampled o3 problems (a first 983-problem attempt timed out)
- **expected:** exploratory
- **result:** code = published for 288/300 (12 timed out at 10 s). Mean nodes/edges: published 13.9/39.3, code 13.7/38.2, paper-literal recursion 10.4/18.8 (8 answer-only), + literal common-node MATCH 1.7/1.6 (267 answer-only). `[RUN]` 2026-12-02
- **links:** I-11, I-12, I-13, E-12

### T-05 · "Directional" extractor prototype · result: stopped
- **purpose:** does nearest-producer matching remove the I-08…I-10 edges? (P-07)
- **command:** `script: directional.py`, `compare10.py` (scratchpad; may be lost → A-06)
- **input:** 10 problems
- **expected:** fewer edges with no lost real edges
- **result:** stopped by the user before results. The approach was continued as M-07. 2026-12-02
- **links:** M-06, D-12, E-13

### T-06 · Hand-checked dataflow graphs · result: pass
- **purpose:** does the dataflow tracer produce exactly the correct graph on hand-checked problems? (P-07, P-14)
- **command:** `python -m pytest human_reasoning/tests`
- **input:** #1 robe, #316 marbles, #432 dragons (number words), #856 glue sticks (rounding)
- **expected:** edge sets equal to the hand-made sets in `tests/test_dataflow.py`
- **result:** pass after fixing a fraction-grouping bug and a node-id collision (2026-12-02). Re-run 2026-12-03: `4 passed in 0.83s` (after installing dependencies, P-05). `[RUN]`
- **links:** M-07, I-19, E-17, E-22

### T-07 · Dataflow tracer on the fixed test set · result: pass
- **purpose:** precision of the new tracer at scale (P-07); find new failure types
- **command:** `python human_reasoning/src/dataflow_tracer.py --limit 10`, then without `--limit`
- **input:** `human_reasoning/data/gsm8k_test50.json` (10 hand-picked + 40 seeded random, D-15)
- **expected:** far fewer edges than the KisMATH tracer, no unresolved guesses
- **result:** 10.3 nodes / 10.0 edges vs 23.5 edges for the KisMATH tracer. 4 answer-only. 501 edges = 430 exact / 55 ambiguous / 7 inferred / 9 implicit. 20 operands unresolved in 15 problems. Found and fixed P-08, P-10 and leading-dot decimals (M-10). `[RUN]` 2026-12-02
- **links:** I-20, M-08, M-09, M-10, E-18

### T-08 · Dataflow tracer on the first 50 GSM8K test rows · result: pass
- **purpose:** is T-07 representative? (P-07)
- **command:** `python human_reasoning/src/dataflow_tracer.py --gsm8k-first 50 --kismath-format`
- **input:** `openai/gsm8k` test rows 0–49 (3 overlap the test set; 37 have o3 graphs)
- **expected:** similar numbers to T-07
- **result:** 10.0 nodes / 9.8 edges. 492 edges = 442 exact / 45 ambiguous / 2 inferred / 3 implicit. 15 operands unresolved in 14 problems. 4 answer-only (#13, #24 → P-11; #14, #43 → P-12). `[RUN]` 2026-12-02
- **links:** I-22, M-13, E-20

### T-09 · Viewer with dataflow graphs · result: pass
- **purpose:** does the viewer show dataflow graphs and deep links? (P-09 inspection)
- **command:** load `viz/index.html` in jsdom (script not recorded)
- **input:** `viz/data.json` from `export_comparison.py --dataflow`
- **expected:** toggle, filter and `#p<id>` links work
- **result:** works. The `#p<id>` link bug was found and fixed (M-12). `[RUN]` 2026-12-02
- **links:** M-11, M-12, E-19

### T-10 · Robe problem walkthrough · result: info
- **purpose:** understand the over-connection on one problem (P-07)
- **command:** manual; edge list checked against `viz/data.json`
- **input:** GSM8K test #1, o3 and human
- **expected:** exploratory
- **result:** human graph from the code: 7 nodes / 14 edges, correct is 7 edges; o3: 8 / 20, correct ≈ 8. Every wrong edge explained by I-08…I-10 (§11). `[RUN]` 2026-12-02
- **links:** E-09, E-15, §11

### T-11 · Robe output in KisMATH format · result: pass
- **purpose:** record what the final dataflow output looks like (P-07 output)
- **command:** `python human_reasoning/src/dataflow_tracer.py --limit 1 --kismath-format --output <path>/robe.json`
- **input:** test-set problem #1
- **expected:** the 7 hand-checked edges in KisMATH's schema
- **result:** 7 nodes, 7 edges, as listed in P-07 **output**. The report shows 1 `inferred` edge ("half" → `2/2`). `[RUN]` 2026-12-03
- **links:** E-22

## 4. Decisions

| ID | Date | Question | Decision | By |
|---|---|---|---|---|
| D-01 | 2026-12-02 | Where does `human_reasoning/src` live? | Inside the KisMATH repo (`human_reasoning/`), because it imports KisMATH modules | default (agent) |
| D-02 | 2026-12-02 | Reuse or rewrite the extractor? | Reuse `TracerGSM8K.trace` unchanged; adapt the input text instead (subclass `HumanTracerGSM8K`) | user asked to reuse code |
| D-03 | 2026-12-02 | Output format? | Same schema as KisMATH `gsm8k_graph.json` + `source`, `n_formulas` | default (agent) |
| D-04 | 2026-12-02 | Convert unannotated arithmetic? | Only when the left side evaluates to the stated result | default (agent) |
| D-05 | 2026-12-02 | Where do o3 traces come from? | HF `espressovi/KisMATH` `GSM8K/graph.json` (the repo's `outputs/` is empty) | — (only source) |
| D-06 | 2026-12-02 | How to visualise the comparison? | Interactive HTML viewer | user request |
| D-07 | 2026-12-02 | Publish as claude.ai artifact? | **No.** Prefer localhost or SVG files; ask before any publish. The already-published private artifact is kept unless the user asks to delete it | decided (user) |
| D-08 | 2026-12-02 | What goes in git? | Ignore caches, venvs, `.env`, `graphify-out/`, generated viewer data, `human_reasoning/outputs/*` | user request; contents default (agent) |
| D-09 | 2026-12-02 | Keep the paper PDF in git? | No; `paper/` gitignored | decided (user) |
| D-10 | 2026-12-02 | Keep research notes/reports in git? | No; `reports/`, `research_notes/` gitignored | default (agent) |
| D-11 | 2026-12-02 | What does "the graph works" mean? | A good causal graph: edges = values actually used (precision and recall at number level) | decided (user) |
| D-12 | 2026-12-02 | How big should comparison runs be? | 10 problems first; extend to 50 only if they look right | decided (user) |
| D-13 | 2026-12-02 | Nodes per calculation in the new tracer? | Separate left-side and result nodes (`2/2`, `1`) joined by an edge, so KisMATH's path tools stay usable | decided (user) |
| D-14 | 2026-12-02 | Where to build the fixed tracer? | New file in `human_reasoning/src/`; KisMATH code untouched | decided (user) |
| D-15 | 2026-12-02 | Scope of the fixed tracer and evaluation? | Human traces only; a fixed test set of 50 problems instead of the whole dataset | decided (user) |
| D-16 | 2026-12-03 | Documentation format? | Issue records (problem, cause, decisions, tests, solution, output), written for agents first and people second; two levels (Benchmark + component) | decided (user) |
| D-17 | 2026-12-03 | How are goals tracked? | `GUIDANCE.md` with goals that serve Benchmark `B-G-01`; every change gets a GC record (§9) with an explanation and a `### Goals` changelog line (Added / Dropped / Completed) | decided (user) |

## 5. Modifications

| ID | Date | Change | Where | Fixes / effect |
|---|---|---|---|---|
| M-01 | 2026-12-02 | `<<expr=res>>` → `$expr=res$`; `*`→`\times`, `.5`→`0.5`, `%`→`/100`; currency `$`→`\$` | `src/annotations.py` | P-13: human text readable by the unchanged tracer |
| M-02 | 2026-12-02 | `kismath_bridge.py`: chdir + `sys.path` shim to import KisMATH modules | `src/kismath_bridge.py` | P-13: reuse without modifying KisMATH |
| M-03 | 2026-12-02 | Find the visible left side by the expression's first operand, walk back over repeated copies, keep a leading `$` | `src/annotations.py` `_visible_lhs_start` | P-01 |
| M-04 | 2026-12-02 | Convert unannotated `a op b = c` only if it evaluates correctly | `src/annotations.py` `convert_plain_equations` | P-02: 78 → 50 answer-only |
| M-05 | 2026-12-02 | `<meta charset="utf-8">`; LaTeX prettifier handles `\frac12`, `\frac1{15}`, `\text{}` inside fractions, `\&` | `viz/index.html` | P-03: 0 unconverted LaTeX in 983 problems |
| M-06 | 2026-12-02 | **Superseded by M-07 for human text; untested for o3:** "directional" extractor: result ← its left side; each operand ← nearest earlier node with equal value; answer ← nearest equal result; compare operands by written numbers, not sympy sub-trees | scratchpad `directional.py` (A-06) | P-07 (T-05 stopped) |
| M-07 | 2026-12-02 | **Dataflow tracer** (human only): reads `<<expr=res>>` natively, keeps human text. Nodes = question numbers/words, left side, result, implicit constants. Each operand gets ONE source (nearest earlier result → question digits → question words incl. `half`→÷2, `one-fifth`→÷5 → unit constant → unresolved). Left side → result edge. Answer ← equal result, else round/×100/÷100 (`implicit`). Confidence on every edge. `q`-prefixed question ids (I-19) | `src/dataflow_tracer.py` | P-07, P-14, P-04 (units kept); I-20 |
| M-08 | 2026-12-02 | Implicit constants (60, 24, 7, 12, 100, …) only when a matching unit word is in the problem | `src/dataflow_tracer.py` | P-08 |
| M-09 | 2026-12-02 | Repeated question values are used up in question order | `src/dataflow_tracer.py` `resolve` | P-10 |
| M-10 | 2026-12-02 | Plain-equation regex accepts leading-dot decimals (`.20*20 = 4`) | `src/annotations.py` `_NUM` | P-02; also affects `human_graphs.py` on re-run |
| M-11 | 2026-12-02 | Viewer shows dataflow graphs. `export_comparison.py --dataflow` adds `record.dataflow` (edges `[u, v, confidence]`, `report`). Human column gets a Dataflow / KisMATH tracer toggle (default dataflow) on the 50 test problems. Also: "Test set (dataflow)" filter; ambiguous edges dashed orange, inferred/implicit dotted; constants as dashed boxes; unresolved operands listed; mean-edges metric for the test set | `src/export_comparison.py`, `viz/index.html` | Lets P-09 cases be inspected by eye |
| M-12 | 2026-12-02 | Viewer bug fix: `#p<id>` links were ignored because the hash was rewritten before being read | `viz/index.html` boot | Deep links work (T-09) |
| M-13 | 2026-12-02 | `dataflow_tracer.py --gsm8k-first N [--split test] --kismath-format`: traces the first N rows of `openai/gsm8k`. Output has exactly KisMATH `graph.json` record fields (`unique_id` = row index, `ground_truth`, `question`, `reasoning`, `model_answer`, `graph` in networkx adjacency format); nodes/edges carry extra `role`/`kind`/`confidence`. Tracer reports go to `<output>.report.json` | `src/dataflow_tracer.py` | I-22 |

## 6. Findings

### 6.1 About the human-solution pipeline
- **I-01**: `TracerGSM8K` accepts any text whose math is in `$…$` and whose answer is passed in. Only its input layer (`__call__`, `_preprocess`, `_get_formulas`, `_strip_context`, `_filter`) assumes o3's output format. `[CODE]` `utils/ParseGSM8K.py:25-50,148-182,214`
- **I-02**: The o3 prompt (`templates/gsm8k/system.txt`) enforces exactly the format the tracer parses: all math in `$…$`, no `$` for money, answer as `(53)`. `[CODE]`
- **I-03**: GSM8K solution **text** is human-written, but the `<<expr=result>>` calculator notes were added by hard-coded logic plus a fine-tuned language model ("highly unlikely to be incorrect … not uncommon to ignore some lines"). So human graphs = human prose + machine-added calculations. `[EXT]` Cobbe et al. 2021, App. C. *Supersedes the earlier description of the notes as human annotations.*
- **I-04**: After M-03/M-04, 50/991 (≈ 5%) human graphs contain only the answer node. Causes: final step written in words (rounding "6.75 → 7"), unit changes (dollars → cents), algebra (`2(3)+4`). `[RUN]` `human_graphs.py --source kismath`
- **I-05**: Output is schema-compatible with KisMATH: `src/Graph.py` `Paths.create_paths` finds paths for 940/991 problems. `[RUN]`

### 6.2 Human vs o3 graphs
- **I-06**: Medians over 983 shared problems (human vs o3): reasoning length 218 vs 245 chars; nodes 11 vs 13; edges 22 vs 33; longest question→answer chain 4 vs 5; answer-only graphs 50 vs 0. `[RUN]`
- **I-07**: o3 graphs are larger mainly because o3 restates each given number as its own formula (`Blue fiber required: $2$`) and writes every step as math. This is not evidence of different reasoning. o3 has 0 answer-only graphs because KisMATH kept only correct answers and hand-fixed ≈ 10% of graphs. `[RUN]` `[PAPER]` §3.1 `[INFER]`

### 6.3 Why the graphs are over-connected (code)
- **I-08**: `_node_expansion` recurses with `formula["parsed"]`, which holds **all sides of the matched term's equation**. So both sides of `a = b` get identical parents, and no edge is ever drawn between the two sides of one equation. `[CODE]` `ParseGSM8K.py:67-85` `[RUN]` robe example
- **I-09**: `_node_expansion` links **every** earlier matching term, not the nearest producer, creating shortcut edges (e.g. question `2` → `3`). `_prune_graph` never removes them. `[CODE]` `:67-85, :184-212`
- **I-10**: `_match` compares every pair of sub-expressions of sympy trees with `simplify(i-j)==0` **or** `simplify(i+j)==0`. sympy stores `a/b` as `a·b⁻¹`, so every division contains `-1` and `b⁻¹`; e.g. `1/2` → `[1, 2, -1, 1/2]`. Result: `½` matches anything containing `1` or `2`, and unrelated divisions match each other. `[CODE]` `:87-100` `[RUN]`

### 6.4 Paper vs implementation
- **I-11**: Paper Algorithm 1 (`[PAPER]` §3.1, p.4) recurses on the single matched node and defines MATCH as "exact string match or parse trees share a common node". Taken literally, this **cannot link a result to its own computation** (`3` shares no tree node with `2 + 1`), so graphs fall apart: 267/300 answer-only in our literal variant. `[RUN]` T-04
- **I-12**: The code reproduces the published o3 edge sets exactly for **288/300** sampled problems (the other 12 timed out at 10 s). The published dataset is therefore the code's output, not the paper's algorithm. `[RUN]` T-04
- **I-13**: Mean graph size on the 300 sample: published 13.9 nodes / 39.3 edges; code 13.7 / 38.2; paper-literal recursion only 10.4 / 18.8 (8 answer-only); + literal common-node MATCH 1.7 / 1.6 (267 answer-only). Paper Table 1 reports 14.2 ± 4.6 nodes, 40.8 ± 30.4 edges. `[RUN]` `[PAPER]`
- **I-14**: Behaviour in the code that the paper does not document: value matching via `simplify`, sign-flip matching, whole-equation search queries, merging of nested spans, and cycle-breaking heuristics in `_prune_graph`. `[CODE]`
- **I-15**: Paper line 8 stops when `|context| ≤ |Q̂|`; the code uses `<`. The paper's version would never link the first reasoning step to the question, so this is likely a typo in the paper. `[PAPER]` `[CODE]` `[INFER]`
- **I-18**: Conclusion: the paper's algorithm as written under-connects, and the code over-connects; neither meets the working definition of a valid causal graph. The paper's extrinsic validation (LLMs favour CCGraph paths) shows that the graphs carry signal, not that individual edges are correct. `[INFER]` from I-11…I-13

### 6.5 Ground truth availability
- **I-16**: No released, human-verified, number-level causal graphs exist for GSM8K or MATH500. Closest: Tan (2023) hand-built graphs for 27 GSM8K problems (20 in our set), never released; PERL (Mukherjee et al. 2025) step-level premise links on 77 of our GSM8K + 9 MATH500 problems, generated by o1-preview. `[EXT]` research report
- **I-17**: A **silver** (machine-made, mostly right) reference can be derived from GSM8K `<<…>>` notes: 1/4,282 notes are arithmetically wrong, but 16% of operands are untraceable (number words, implicit constants). Precision against it is fair only on the **529** test problems with every operand traced; recall is fair on all. `[EXT]` `[INFER]`

### 6.6 Dataflow tracer
- **I-19**: KisMATH node ids are character spans, but question spans index the question and reasoning spans index the solution, so two different nodes can get the same id and silently merge (robe: question `2` and result `1` are both `(13, 14)` in the raw human text). Detectable collisions: 0 in the published o3 graphs, 1 in our old human graphs (#612). This is a lower bound, since merges with the same label are invisible. The dataflow tracer prefixes question ids with `q`. `[RUN]` `[CODE]`
- **I-20**: On the fixed 50-problem set, the dataflow tracer gives 10.3 nodes / 10.0 edges per graph vs 10.3 / 23.5 for the KisMATH tracer on the same problems. 4 answer-only (old: 6). 501 edges = 430 exact, 55 ambiguous, 7 inferred, 9 implicit. 20 operands unresolved in 15 problems (reported, never guessed). The 4 hand-checked graphs match exactly. `[RUN]` `dataflow_tracer.py`
- **I-21**: Remaining errors are concentrated in `ambiguous` edges, where the same value exists in two places (e.g. #493: result `$2.00` chosen over "2 packs"; `$4.00` vs "4 to a pack"). Telling them apart needs the surrounding words (units/nouns), not values. `[RUN]` `[INFER]`
- **I-22**: First 50 rows of the `openai/gsm8k` test split (rows 0–49; 3 overlap the fixed test set, 37 have o3 graphs): 10.0 nodes / 9.8 edges per graph. 492 edges = 442 exact, 45 ambiguous, 2 inferred, 3 implicit. 15 operands unresolved in 14 problems. 4 answer-only: #13, #24 algebra (P-11); #14, #43 unannotated final lines that the plain-equation pass rejects (P-12). These numbers are close to the fixed set (I-20), so I-20 was not a lucky sample. `[RUN]` `outputs/gsm8k_test_first50_dataflow.json`
- **I-23**: In a fresh container (2026-12-03), tests need `networkx`, `sympy`, `antlr4-python3-runtime==4.11`, `toml` and `jinja2` (imported via KisMATH modules) plus `pytest`. With them, T-06 passes in under 1 s. `[RUN]`

## 7. Actions

| ID | Action | Status | Links |
|---|---|---|---|
| A-01 | Run M-06 vs code vs published on 10 problems; if sensible, 50 | done (human, as M-07) | I-20; o3 out of scope (D-15) |
| A-02 | Build silver reference graphs from GSM8K `<<…>>` notes; report precision on the 529 fully traced problems, recall on all | proposed | P-15, I-17 |
| A-03 | Check overlap of GSM-Symbolic's 100 templates with our 991 problems; check CC-BY-NC-ND implications | proposed | P-15; research report A2 |
| A-04 | Hand-annotate a gold set, starting with the 20 Tan (2023) problems in our set; two annotators, report agreement | proposed | P-15, I-16 |
| A-05 | Speed up the tracer (memoise expansion, cheaper match) | proposed | P-06 |
| A-06 | Move experiment scripts from the scratchpad into `human_reasoning/experiments/` (not present in the workspace copy on 2026-12-03; they may be lost) | proposed | T-04, T-05 |
| A-07 | Static SVG exports of human vs o3 graphs | proposed | Offered after D-07 |
| A-08 | Implement format-specific readers in KisMATH (GSM8K `<<…>>` native, plain-arithmetic parser) so human text needs no rewrite | done for human text (M-07, outside KisMATH per D-14) | P-04 |
| A-09 | Decide whether to delete the published artifact (`claude.ai/artifact/6owtxUG6KsPRCoVbNUKX7j`) or update it | proposed | Only on user request (D-07) |
| A-10 | Use surrounding words (nouns/units after numbers) to break `ambiguous` value ties | proposed | P-09, I-21 |
| A-11 | Show dataflow graphs in the viewer | done | M-11; `http://127.0.0.1:8777/#p493` |
| A-12 | Accept `x` as times, `%` operands, unit-suffixed numbers (`60g`) and chained `=` in unannotated equations | proposed | P-12 |

## 8. Files and commands

| Path | Role | Tracked in git? |
|---|---|---|
| `human_reasoning/src/human_graphs.py` | CLI: load GSM8K → rewrite → `TracerGSM8K.trace` → JSON (KisMATH schema) | yes |
| `human_reasoning/src/annotations.py` | `<<expr=res>>` → `$expr=res$` rewrite; verified plain-equation pass | yes |
| `human_reasoning/src/kismath_bridge.py` | Imports KisMATH modules (handles `config.toml` cwd + bare imports) | yes |
| `human_reasoning/src/export_comparison.py` | Joins human + o3 graphs into `viz/data.json` | yes |
| `human_reasoning/src/dataflow_tracer.py` | **Dataflow tracer** (M-07): one source per operand; CLI over the test set | yes |
| `human_reasoning/src/make_testset.py` | Builds the fixed test set (deterministic, seed 2026) | yes |
| `human_reasoning/data/gsm8k_test50.json` | Fixed 50-problem test set (D-15) | yes |
| `human_reasoning/tests/test_dataflow.py` | Hand-checked expected graphs (robe, marbles, dragons, glue sticks) | yes |
| `human_reasoning/viz/index.html` | Comparison viewer (summary, scatter, side-by-side graphs) | yes |
| `CHANGELOG.md` (repo root) | Every fork change vs upstream `espressoVi/KisMATH` @ `93b5f64`; update it with every change | yes |
| `human_reasoning/outputs/gsm8k_test{10,50}_dataflow.json`, `gsm8k_test_first50_dataflow.json` | Dataflow tracer output | no (generated) |
| `human_reasoning/outputs/gsm8k_kismath_human_graph.json` | Human graphs for 991 problems (KisMATH tracer) | no (generated) |
| `human_reasoning/viz/data.json` | Viewer data, 983 problems, 4.3 MB | no (generated) |
| `paper/2026.tacl-1.59.pdf` | KisMATH paper | no (not present in workspace copy) |
| `reports/`, `research_notes/` | Deep-research report and notes on ground-truth datasets | no (not present in workspace copy) |
| `graphify-out/` | Knowledge graph of this repo (graphify); an earlier copy was at `/workspaces/Portfolio/graphify-out/` | no (not present on 2026-12-03) |
| Scratchpad: `paper_vs_impl.py`, `directional.py`, `compare10.py` | Experiment scripts for T-04/T-05 | no (see A-06) |

**Rebuild commands** (from the repo root):
```bash
pip install toml networkx sympy "antlr4-python3-runtime==4.11" jinja2 openai tqdm matplotlib datasets numpy pytest   # P-05
python -m pytest human_reasoning/tests                                 # T-06: hand-checked graphs
python human_reasoning/src/human_graphs.py --source kismath            # → outputs/gsm8k_kismath_human_graph.json
python human_reasoning/src/make_testset.py                             # → data/gsm8k_test50.json (already committed)
python human_reasoning/src/dataflow_tracer.py [--limit 10]             # → outputs/gsm8k_test{10,50}_dataflow.json
python human_reasoning/src/dataflow_tracer.py --gsm8k-first 50 --kismath-format  # → outputs/gsm8k_test_first50_dataflow.json (+ .report.json)
python human_reasoning/src/export_comparison.py [--dataflow]          # → viz/data.json (downloads o3 graphs from HF)
cd human_reasoning/viz && python3 -m http.server 8777 --bind 127.0.0.1 # → http://127.0.0.1:8777/
```

## 9. Guidance changes

Every change to [GUIDANCE.md](GUIDANCE.md). GC-02…GC-05 record status changes that happened on 2026-12-02, before the guidance file existed. They were added on 2026-12-03 so that the history is complete.

### GC-01 · 2026-12-03 · G-01…G-07 · added
- **change:** created GUIDANCE.md with goals G-01…G-07 under Benchmark `B-G-01`.
- **explanation:** added because the user asked for guidance at high and low level with one main goal and sub-goals (D-17). The goals were taken from the work recorded in this log:
  - G-01 input compatibility (P-13);
  - G-02 precise graphs (P-07, D-11);
  - G-03 edge correctness (P-15);
  - G-04 paper vs code (I-11…I-18);
  - G-05 viewer (D-06);
  - G-06 o3 fix (dropped, see GC-05);
  - G-07 shared problem set (new, proposed for the CAMA comparison).
- **by:** agent, on user request

### GC-02 · 2026-12-02 · G-01 · achieved
- **change:** G-01 status → achieved.
- **explanation:** achieved by rewriting `<<expr=res>>` as `$expr=res$` (M-01) and importing KisMATH unchanged (M-02). Evidence: 991 problems, 0 failures; 940/991 readable by `Paths` (T-01, T-02).
- **by:** agent (recorded 2026-12-03)

### GC-03 · 2026-12-02 · G-04 · achieved
- **change:** G-04 status → achieved.
- **explanation:** achieved by comparing code, published graphs and a paper-literal variant on 300 o3 problems (T-04). The code reproduces 288/300 published graphs. The over-connection comes from I-08…I-10, and the paper's algorithm under-connects (I-18).
- **by:** agent (recorded 2026-12-03)

### GC-04 · 2026-12-02 · G-05 · achieved
- **change:** G-05 status → achieved.
- **explanation:** achieved with the local viewer (`viz/index.html`): charset/LaTeX fixes (M-05), dataflow toggle (M-11), deep links (M-12). Checked in jsdom (T-09).
- **by:** agent (recorded 2026-12-03)

### GC-05 · 2026-12-02 · G-06 · dropped
- **change:** G-06 (fix o3 graphs) status → dropped.
- **explanation:** dropped because the user limited the fixed tracer and its evaluation to human traces (D-15). The o3 over-connection is documented in P-07 but will not be fixed.
- **by:** user (recorded 2026-12-03)

## 10. Event log

| ID | Date | Event | Outcome / links |
|---|---|---|---|
| E-01 | 2026-12-02 | Built a graphify knowledge graph of KisMATH (215 nodes, 478 edges, 19 communities) | Orientation; central nodes `Tracer`, `TracerGSM8K`, `Prompter` |
| E-02 | 2026-12-02 | Created `human_reasoning/src` to build graphs from `openai/gsm8k`, reusing `TracerGSM8K` unchanged | P-13; M-01, M-02, D-01, D-02, D-03 |
| E-03 | 2026-12-02 | First full run on 991 KisMATH GSM8K problems: 0 failures, 78 answer-only graphs | T-01; P-01, P-02 → M-03, M-04 |
| E-04 | 2026-12-02 | After fixes: 50 answer-only; HF download path tested (200 train → 11 answer-only); KisMATH `Paths` reads output (940/991 have ≥ 1 path) | T-01, T-02; I-04, I-05 |
| E-05 | 2026-12-02 | Located KisMATH's o3 traces: HF `espressovi/KisMATH`, `GSM8K/graph.json` (983 problems, same keys); compared 3 problems + all 983 | T-03; I-06, I-07 |
| E-06 | 2026-12-02 | Built comparison viewer; published as private claude.ai artifact without asking | D-07 (user objected) |
| E-07 | 2026-12-02 | Served viewer on localhost:8777; fixed mojibake (missing charset) and unconverted LaTeX fractions | P-03 → M-05 |
| E-08 | 2026-12-02 | Added KisMATH `.gitignore` and `human_reasoning/outputs/.gitignore` | D-08 |
| E-09 | 2026-12-02 | A screenshot of the robe problem (#1) showed the over-connection; identified the code functions responsible | P-07; I-08, I-09, I-10 |
| E-10 | 2026-12-02 | Updated graphify incrementally (280 nodes, 611 edges, 21 communities) | — |
| E-11 | 2026-12-02 | Downloaded the paper (gitignored); compared Algorithm 1 with the code | I-11, I-12, I-14, I-15. Note: an earlier claim that `paper/` was ignored was wrong (a failed command chain skipped the write); fixed in E-14 |
| E-12 | 2026-12-02 | Ran code vs paper-literal variants on 300 sampled o3 problems (first 983-problem attempt timed out) | T-04; I-12, I-13, P-06 |
| E-13 | 2026-12-02 | Started 10-problem test of a "directional" extractor; user stopped it before results | T-05; M-06, D-12 |
| E-14 | 2026-12-02 | Deep research for published ground-truth graphs (3 researchers + writer); `paper/`, `reports/`, `research_notes/` gitignored | P-15; I-16, I-17, report |
| E-15 | 2026-12-02 | Walked through the robe problem for o3 and human solutions; verified the human graph's 14 edges against data | T-10; §11 worked example; created this file |
| E-16 | 2026-12-02 | User chose graph shape, location and scope for the fix | D-13, D-14, D-15 |
| E-17 | 2026-12-02 | Built fixed test set and dataflow tracer; 4 hand-checked tests pass after fixing a fraction-grouping bug and a node-id collision | T-06; M-07, P-14, I-19 |
| E-18 | 2026-12-02 | Ran 10 problems (D-12), fixed implicit-constant misfire; extended to 50; fixed repeated question values and leading-dot decimals | T-07; I-20, P-08, P-10, M-08…M-10 |
| E-19 | 2026-12-02 | User chose to show dataflow graphs in the local viewer (next-step option 2); exporter and viewer extended, checked by running the page in jsdom | T-09; M-11, M-12 |
| E-20 | 2026-12-02 | User asked for the tracer on the first 50 GSM8K rows, exported in KisMATH `graph.json` format (human graphs only) | T-08; M-13, I-22, P-12 |
| E-21 | 2026-12-03 | Added root `CHANGELOG.md` (all fork changes vs upstream `espressoVi/KisMATH` @ `93b5f64`) and a fork notice in the root README | — |
| E-22 | 2026-12-03 | Added GUIDANCE.md and §9 Guidance changes (D-17, GC-01…GC-05). Restructured this log into the issue-record format (D-16). Added issue records P-13 (input format), P-14 (id collisions), P-15 (no gold reference) for existing work, and test records T-01…T-11. Re-ran T-06 and ran T-11 in the Meta-Reasoning workspace | D-16, I-23 |

## 11. Worked example: robe problem (GSM8K test #1)

**Question:** "A robe takes **2** bolts of blue fiber and **half** that much white fiber. How many bolts in total does it take?" Answer: 3.

| | o3 trace | Human solution (after M-01) |
|---|---|---|
| Text | `$2$` · `$\frac{1}{2}\times 2 = 1$` · `$2 + 1 = 3$` | `$2/2=1$` · `$2+1=3$` |
| Nodes / edges (KisMATH code) | 8 / 20 `[RUN]` | 7 / 14 `[RUN]` (edge list verified against `viz/data.json`) |
| Correct graph | ≈ 8 edges | 7 edges |
| Dataflow tracer (M-07) | — (out of scope, D-15) | 7 / 7, exactly correct (T-06, T-11) |

**Correct human graph (7 edges):** `Q:2→2/2`, `Q:½→2/2`, `2/2→1`, `Q:2→2+1`, `1→2+1`, `2+1→3`, `3→answer`.
**Code's human graph (14 edges):** `{2/2, 1, Q:2, Q:½}` → both `2+1` and `3`; `{Q:2, Q:½}` → both `2/2` and `1`; `2+1→answer`; `3→answer`.
**Errors explained:**
- missing `2/2→1` and `2+1→3` (I-08);
- shortcuts `Q:2→3` and `Q:½→2+1` (I-09);
- `Q:½→1` exists only via sympy's internal `1·2⁻¹` (I-10);
- `Q:½→2/2` is right only by coincidence (the human wrote "half" as `/2`).

The silver reference (I-17) would also attribute the second `2` in `2/2` to the question's `2` instead of to "half".

## 12. Glossary

| Term | Meaning here |
|---|---|
| CCGraph | KisMATH's Causal CoT Graph: nodes = numbers/expressions (question, reasoning, answer); edge u→v = v depends on u |
| Node / term | A span of text parsed as one math expression; an equation `a = b` gives two terms |
| R path | One question → answer path in a CCGraph; KisMATH keeps the k longest (k=5 for GSM8K) |
| Answer-only graph | Pruning left only the answer node: no path back to any question number |
| Shortcut edge | Edge that skips the intermediate step that actually carries the value |
| Silver / gold reference | Answer key made by a program (mostly right, incomplete) vs checked by people |
| Precision / recall | Share of drawn edges that are real / share of real edges that were drawn |
| Edge confidence | Dataflow tracer label: `exact` (one possible source), `ambiguous` (several sources with the same value), `inferred` (number word), `implicit` (unit constant or answer conversion) |
| sympy `postorder_traversal` | Lists every sub-expression of a parsed formula, including internal forms like `2⁻¹` |

## 13. References

- Saha et al. (2026). *KisMATH: Do LLMs Have Knowledge of Implicit Structures in Mathematical Reasoning?* TACL 14:1308–1328. https://aclanthology.org/2026.tacl-1.59/ · data https://huggingface.co/datasets/espressovi/KisMATH
- Cobbe et al. (2021). *Training Verifiers to Solve Math Word Problems* (GSM8K). https://arxiv.org/abs/2110.14168 · https://huggingface.co/datasets/openai/gsm8k
- Tan (2023). *Causal Abstraction for Chain-of-Thought Reasoning in Arithmetic Word Problems.* BlackboxNLP 2023.
- Mukherjee et al. (2025). *Premise-Augmented Reasoning Chains* (PARC/PERL). ICML 2025. https://github.com/SagnikMukherjee/PARC
- Mirzadeh et al. (2024). *GSM-Symbolic.* https://github.com/apple/ml-gsm-symbolic
- Full dataset survey: `reports/GSM8K MATH causal graph datasets.md` (gitignored; not in the workspace copy)
