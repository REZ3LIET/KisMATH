#!/usr/bin/env python3
"""Dataflow tracer: precise causal graphs for GSM8K human solutions (M-07).

Instead of KisMATH's similarity search (every earlier term whose sympy sub-trees
overlap), every number used in a calculation gets exactly ONE source:

    1. the nearest earlier result with the same value,
    2. else a number written in the question (digits),
    3. else a number word in the question ("half", "twice", "three quarters", ...),
    4. else an implicit unit constant (60, 24, 7, 12, 100, ...), shown as its own node,
    5. else it is left unresolved and reported -- never guessed.

Graph shape (decision D-13): each calculation ``a op b = c`` gives a left-side node
(``a op b``) and a result node (``c``) joined by an ``equals`` edge; sources point to
the left-side node; the answer hangs off the result that equals it. Edges carry
``kind`` (operand | equals | answer) and ``confidence``
(exact | ambiguous | inferred | implicit).

The solution text is kept as the human wrote it (calculator tags removed, units kept).
Node ids are KisMATH-style character spans: ``"(start, end)"`` into the reasoning text
for reasoning nodes, ``"q(start, end)"`` into the question for question nodes (the
prefix prevents id collisions between the two strings), ``"const:<n>"`` for implicit
constants. Works with KisMATH's ``Paths`` and the comparison viewer.

Usage (from workdir/KisMATH):
    python human_reasoning/src/dataflow_tracer.py --limit 10      # first 10 of the test set
    python human_reasoning/src/dataflow_tracer.py                 # all 50
"""
import argparse
import json
import re
import sys
from fractions import Fraction
from math import ceil, floor
from pathlib import Path

import networkx as nx
from networkx.readwrite import json_graph

sys.path.insert(0, str(Path(__file__).resolve().parent))
from annotations import (  # noqa: E402  (reused text helpers)
    ANNOTATION, EQUALS_BEFORE, PLAIN_EQUATION, _evaluate, _visible_lhs_start, split_solution,
)
import kismath_bridge  # noqa: E402,F401  (puts KisMATH utils/ on sys.path)
from TextNumbers import TextNumbers  # noqa: E402  (reused KisMATH number-word reader)

HUMAN_ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- numbers ----------
DIGIT_NUM = re.compile(
    r"(?<![\w.])(?P<int>\d{1,3}(?:,\d{3})+|\d+)(?:\.(?P<dec>\d+))?"
    r"(?:\s*/\s*(?P<den>\d+))?(?P<pct>\s*%|\s+percent\b)?"
)
_ORD = {"half": 2, "halves": 2, "third": 3, "quarter": 4, "fourth": 4, "fifth": 5, "sixth": 6,
        "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10}
_CARD = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
FRACTION_WORD = re.compile(
    r"\b(?:(?P<n>a|an|one|two|three|four|five)[\s-]+)?(?P<d>half|halves|third|quarter|fourth|fifth|"
    r"sixth|seventh|eighth|ninth|tenth)s?\b", re.IGNORECASE)
EXTRA_WORDS = {"dozen": 12, "dozens": 12, "pair": 2, "pairs": 2, "triple": 3, "quadruple": 4}
# Implicit constants are allowed only when a matching unit word appears in the problem
# (otherwise e.g. "7" from "8 - 1 bottles" would be mistaken for "7 days"; see P-08).
IMPLICIT_CONSTANTS = {
    60: r"minute|hour|second", 24: r"hour|day", 7: r"week|day", 12: r"month|year|dozen|inch|foot|feet",
    100: r"percent|%|cent|century", 1000: r"thousand|kilo|meter|gram|liter|litre|ml\b",
    365: r"year|day", 52: r"week|year", 30: r"month|day", 10: r"dime|decade",
}
EXPR_TOKEN = re.compile(r"(\d+(?:\.\d+)?|\.\d+)(%)?")


def to_value(text):
    """'1,000' / '6.75' / '.5' / '2/5' -> Fraction, or None."""
    t = text.replace(",", "").replace("$", "").strip()
    try:
        if "/" in t:
            a, b = t.split("/", 1)
            return Fraction(Fraction(a.strip()), Fraction(b.strip()))
        return Fraction(t)
    except (ValueError, ZeroDivisionError):
        return None


def same(a, b):
    return a is not None and b is not None and a == b


class Source:
    """A place a number can come from: question number, question word, result, constant."""

    def __init__(self, node_id, label, kind, values, order, divisor_values=()):
        self.node_id, self.label, self.kind = node_id, label, kind
        self.values = set(values)                 # values it provides as a plain operand
        self.divisor_values = set(divisor_values)  # extra values it provides after a "/"
        self.order = order                         # position for "nearest earlier"

    def provides(self, value, as_divisor):
        return value in self.values or (as_divisor and value in self.divisor_values)


# ---------------------------------------------------------------- tracer -----------
class DataflowTracer:
    textnumbers = TextNumbers()

    # ---- question ----
    def question_sources(self, question):
        found = []
        for m in DIGIT_NUM.finditer(question):
            base = to_value(m.group("int") + (("." + m.group("dec")) if m.group("dec") else ""))
            if base is None:
                continue
            vals, div = {base}, set()
            if m.group("den"):
                frac = to_value(f"{base}/{m.group('den')}")
                vals = {frac}
            if m.group("pct"):
                vals |= {v / 100 for v in vals}
            found.append(((m.start(), m.end()), m.group(0).strip(), "question", vals, div))
        for m in FRACTION_WORD.finditer(question):
            d = _ORD[m.group("d").lower()]
            n = _CARD.get((m.group("n") or "one").lower(), 1)
            found.append(((m.start(), m.end()), m.group(0), "question_word", {Fraction(n, d)},
                          {Fraction(d)} if n == 1 else set()))
        for t in self.textnumbers(question):
            v = to_value(t["text"])
            if v is not None:
                found.append((tuple(t["idx"]), question[t["idx"][0]:t["idx"][1]], "question_word", {v}, set()))
        for m in re.finditer(r"\b(" + "|".join(EXTRA_WORDS) + r")\b", question, re.IGNORECASE):
            found.append(((m.start(), m.end()), m.group(0), "question_word", {Fraction(EXTRA_WORDS[m.group(0).lower()])}, set()))
        # keep the longest span where spans overlap ("three quarters" beats "three")
        found.sort(key=lambda f: (f[0][0], -(f[0][1] - f[0][0])))
        kept, end = [], -1
        for f in found:
            if f[0][0] >= end:
                kept.append(f)
                end = f[0][1]
        # "q" prefix: question and reasoning spans index different strings and can collide
        # (robe: question "2" and result "1" are both (13, 14)); see I-19.
        return [Source("q" + str(span), text, kind, vals, span[0], div) for span, text, kind, vals, div in kept], kept

    # ---- solution text -> calculations ----
    def calculations(self, body):
        """Return (reasoning_text, calcs). Each calc: lhs_span, res_span, expr, result."""
        out, calcs, cur = "", [], 0

        def add_plain(segment):
            nonlocal out
            base = len(out)
            out += segment
            for m in PLAIN_EQUATION.finditer(segment):
                value, expr = _evaluate(m.group("lhs"))
                res = to_value(m.group("res"))
                if value is None or res is None or abs(Fraction(value).limit_denominator() - res) > Fraction(1, 10**6):
                    continue
                ls, le = m.span("lhs")
                calcs.append({"lhs_span": (base + ls, base + le), "res_span": (base + m.start("res"), base + m.end("res")),
                              "expr": expr, "result": m.group("res").replace(",", ""), "source": "plain"})

        for m in ANNOTATION.finditer(body):
            expr, result = m.group("expr").strip(), m.group("res").strip()
            if not expr or not result:
                continue
            add_plain(body[cur:m.start()])
            floor_pos = calcs[-1]["res_span"][1] if calcs else 0
            eq = EQUALS_BEFORE.search(out)
            start = _visible_lhs_start(out, len(out), expr, floor_pos)
            if eq is not None and start is not None and start < eq.start():
                lhs_span = (start, len(out[:eq.start()].rstrip()))
            else:                                    # no visible left side: insert the expression
                if out and not out[-1].isspace():
                    out += " "
                lhs_span = (len(out), len(out) + len(expr))
                out += expr + " = "
            after = body[m.end():]
            rm = re.match(r"\s*\$?\s*(\d[\d,]*(?:\.\d+)?)", after)
            if rm and rm.group(1).replace(",", "") == result.replace(",", ""):
                res_span = (len(out) + rm.start(1), len(out) + rm.end(1))
                out += after[:rm.end()]
                cur = m.end() + rm.end()
            else:
                res_span = (len(out), len(out) + len(result))
                out += result
                cur = m.end()
            calcs.append({"lhs_span": lhs_span, "res_span": res_span, "expr": expr,
                          "result": result.replace(",", ""), "source": "annotation"})
        add_plain(body[cur:])
        calcs.sort(key=lambda c: c["res_span"][0])
        return out, calcs

    # ---- operands ----
    @staticmethod
    def operands(expr, known_values):
        """Operand slots in a calculator expression; 'a/b' is one slot if some source has value a/b."""
        toks = [(m.start(), m.end(), m.group(1), bool(m.group(2))) for m in EXPR_TOKEN.finditer(expr)]
        slots, i = [], 0
        while i < len(toks):
            s, e, txt, pct = toks[i]
            whole = len(toks) == 2 and i == 0            # "a/b" IS the calculation, not an operand
            if not whole and i + 1 < len(toks) and re.fullmatch(r"\s*/\s*", expr[e:toks[i + 1][0]]):
                frac = to_value(f"{txt}/{toks[i + 1][2]}")
                if frac in known_values:
                    slots.append({"text": f"{txt}/{toks[i + 1][2]}", "value": frac, "divisor": False})
                    i += 2
                    continue
            value = to_value(txt)
            if pct and value is not None:
                value = value / 100
            divisor = bool(re.search(r"/\s*\(?\s*$", expr[:s]))
            slots.append({"text": txt + ("%" if pct else ""), "value": value, "divisor": divisor})
            i += 1
        return slots

    def resolve(self, slot, results, qsources, used):
        """Pick ONE source for an operand. Returns (source, confidence) or (None, None)."""
        v, div = slot["value"], slot["divisor"]
        res = [r for r in reversed(results) if r.provides(v, div)]
        # repeated question values ("2 subs ... 2 bags ... 2 cookies") are used up in
        # question order: unused occurrences first (P-10)
        by_use = lambda q: (q.node_id in self._q_used, q.order)
        qdig = sorted((q for q in qsources if q.kind == "question" and q.provides(v, div)), key=by_use)
        qword = sorted((q for q in qsources if q.kind == "question_word" and q.provides(v, div)), key=by_use)
        ranked = res + qdig + qword
        if not ranked:
            words = IMPLICIT_CONSTANTS.get(int(v)) if v is not None and v.denominator == 1 else None
            if words and re.search(words, self._context, re.IGNORECASE):
                return "constant", "implicit"
            return None, None
        choice = ranked[0]
        confidence = "exact" if len(ranked) == 1 else "ambiguous"
        if choice.node_id in used:                  # same source twice in one expression (2/2)
            alt = [c for c in ranked if c.node_id not in used]
            if alt:
                return alt[0], "inferred"
        return choice, confidence

    # ---- graph ----
    def trace(self, question, answer_field):
        body, final = split_solution(answer_field)
        self._context = question + "\n" + body          # used to justify implicit constants
        self._q_used = set()                              # question nodes already consumed
        reasoning, calcs = self.calculations(body)
        qsources, _ = self.question_sources(question)
        G = nx.DiGraph()
        report = {"unresolved": [], "ambiguous": 0, "inferred": 0, "implicit": 0}
        known = set().union(*(q.values for q in qsources)) if qsources else set()   # grows with earlier results
        results = []
        for k, c in enumerate(calcs):
            lhs_id, res_id = str(tuple(c["lhs_span"])), str(tuple(c["res_span"]))
            G.add_node(lhs_id, label=(c["expr"], "reasoning"), role="expression")
            G.add_node(res_id, label=(c["result"], "reasoning"), role="result")
            G.add_edge(lhs_id, res_id, kind="equals", confidence="exact")
            used = set()
            for slot in self.operands(c["expr"], known):
                src, conf = self.resolve(slot, results, qsources, used)
                if src is None:
                    report["unresolved"].append({"calc": c["expr"], "operand": slot["text"]})
                    continue
                if src == "constant":
                    cid = f"const:{slot['text']}"
                    G.add_node(cid, label=(slot["text"], "constant"), role="constant")
                    G.add_edge(cid, lhs_id, kind="operand", confidence="implicit")
                    report["implicit"] += 1
                    continue
                if src.node_id not in G:
                    G.add_node(src.node_id, label=(src.label, "question"), role=src.kind)
                G.add_edge(src.node_id, lhs_id, kind="operand", confidence=conf)
                used.add(src.node_id)
                self._q_used.add(src.node_id)
                if conf in ("ambiguous", "inferred"):
                    report[conf] += 1
            results.append(Source(res_id, c["result"], "result", {to_value(c["result"])}, k))
            known.add(to_value(c["result"]))
        G.add_node("answer", label=(final, "answer"), role="answer")
        self._link_answer(G, final, results, qsources, report)
        G = self._prune(G)
        report["answer_only"] = G.number_of_nodes() <= 1
        return reasoning, final, G, report

    def _link_answer(self, G, final, results, qsources, report):
        target = to_value(final)
        for r in reversed(results):
            if same(r.values and next(iter(r.values)), target):
                G.add_edge(r.node_id, "answer", kind="answer", confidence="exact")
                return
        transforms = (("round up", lambda x: Fraction(ceil(x))), ("round down", lambda x: Fraction(floor(x))),
                      ("round", lambda x: Fraction(round(x))), ("x100", lambda x: x * 100), ("/100", lambda x: x / 100))
        for r in reversed(results):
            v = next(iter(r.values))
            for name, f in transforms:
                if v is not None and same(f(v), target):
                    G.add_edge(r.node_id, "answer", kind="answer", confidence="implicit", transform=name)
                    report["implicit"] += 1
                    return
        for q in qsources:
            if target in q.values:
                if q.node_id not in G:
                    G.add_node(q.node_id, label=(q.label, "question"), role=q.kind)
                G.add_edge(q.node_id, "answer", kind="answer", confidence="exact")
                return
        report["unresolved"].append({"calc": "answer", "operand": final})

    @staticmethod
    def _prune(G):
        """Keep nodes on a question -> answer path; constants stay if they feed a kept node."""
        if "answer" not in G:
            return G
        reach_answer = nx.ancestors(G, "answer") | {"answer"}
        q_nodes = [n for n, d in G.nodes(data=True) if d["label"][1] == "question"]
        from_q = set(q_nodes).union(*(nx.descendants(G, q) for q in q_nodes)) if q_nodes else set()
        keep = reach_answer & from_q
        if keep:
            keep.add("answer")
            keep |= {n for n, d in G.nodes(data=True)
                     if d["label"][1] == "constant" and any(s in keep for s in G.successors(n))}
        else:
            keep = {"answer"}
        return G.subgraph(keep).copy()


# ---------------------------------------------------------------- CLI --------------
def load_gsm8k_first(n, split="test"):
    """First n rows of openai/gsm8k (keys = row index, as in KisMATH)."""
    from datasets import load_dataset
    ds = load_dataset("openai/gsm8k", "main", split=split)
    return {str(i): {"question": ds[i]["question"], "answer": ds[i]["answer"],
                     "ground_truth": ds[i]["answer"].split("####")[-1].strip().replace(",", "")}
            for i in range(min(n, len(ds)))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--testset", type=Path, default=HUMAN_ROOT / "data" / "gsm8k_test50.json")
    ap.add_argument("--gsm8k-first", type=int, default=None, metavar="N",
                    help="instead of --testset, trace the first N rows of openai/gsm8k --split")
    ap.add_argument("--split", default="test")
    ap.add_argument("--kismath-format", action="store_true",
                    help="write exactly KisMATH graph.json fields (unique_id, ground_truth, question, "
                         "reasoning, model_answer, graph); tracer reports go to <output>.report.json")
    ap.add_argument("--limit", type=int, default=None, help="only the first N problems (D-12: 10 first)")
    ap.add_argument("--output", type=Path, default=None)
    args = ap.parse_args()
    if args.gsm8k_first:
        problems = load_gsm8k_first(args.gsm8k_first, args.split)
        default_name = f"gsm8k_{args.split}_first{len(problems)}_dataflow.json"
    else:
        problems = json.loads(args.testset.read_text())["problems"]
        default_name = None
    keys = list(problems)[: args.limit] if args.limit else list(problems)
    output = args.output or HUMAN_ROOT / "outputs" / (default_name or f"gsm8k_test{len(keys)}_dataflow.json")
    tracer, result, reports = DataflowTracer(), {}, {}
    for key in keys:
        p = problems[key]
        reasoning, final, G, report = tracer.trace(p["question"], p["answer"])
        rec = {
            "unique_id": key if args.kismath_format else f"gsm8k/{args.split}/{key}",
            "ground_truth": p["ground_truth"], "question": p["question"],
            "reasoning": reasoning, "model_answer": final, "graph": json_graph.adjacency_data(G),
        }
        if args.kismath_format:
            reports[key] = report
        else:
            rec.update({"source": "human", "tracer": "dataflow", "report": report})
        result[key] = rec
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False))
    if reports:
        output.with_suffix(".report.json").write_text(json.dumps(reports, indent=2, ensure_ascii=False))
    print(f"{len(result)} graphs -> {output}")


if __name__ == "__main__":
    main()
