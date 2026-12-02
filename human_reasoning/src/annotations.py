"""Turn a GSM8K human solution into reasoning text the KisMATH tracer can read.

GSM8K solutions mark each calculation with a calculator annotation::

    Solomon had 20+50 = <<20+50=70>>70 marbles.

KisMATH's ``TracerGSM8K`` instead finds formulas as ``$...$`` spans in the
reasoning text. This module rewrites each annotated calculation as one such
span, using the machine-readable expression from the annotation::

    Solomon had $20+50=70$ marbles.

Everything outside a calculation is kept as written. Currency dollar signs in
the human text are escaped (``\\$``) so the tracer does not read them as
formula delimiters.
"""
import re

ANNOTATION = re.compile(r"<<(?P<expr>[^<>]*?)=(?P<res>[^<>=]*)>>")
FINAL_ANSWER = re.compile(r"^\s*####\s*(?P<ans>.+?)\s*$", re.MULTILINE)
# "... = " or "... = $" right before an annotation.
EQUALS_BEFORE = re.compile(r"=\s*\$?\s*$")
# Visible arithmetic just before the "=": digits, operators, brackets, money.
VISIBLE_LHS = re.compile(r"(?:[\d.,+\-*/x×÷()%$]|\s)+$")
LEADING_JUNK = " \t,.+-*/x×÷$"
FIRST_OPERAND = re.compile(r"\d+(?:\.\d+)?|\.\d+")
MAX_LHS_CHARS = 80


def split_solution(answer):
    """Return ``(solution_body, final_answer)`` for a GSM8K ``answer`` field."""
    match = FINAL_ANSWER.search(answer)
    if match is None:
        raise ValueError("No '#### <answer>' line in GSM8K answer.")
    final = match.group("ans").replace(",", "").strip()
    return answer[: match.start()].rstrip(), final


def expr_to_latex(expr):
    """Calculator expression -> LaTeX that sympy's ``parse_latex`` accepts."""
    expr = expr.replace(",", "").replace("$", "").strip()
    expr = re.sub(r"(?<![\d)])\.(\d)", r"0.\1", expr)        # .5  -> 0.5
    expr = re.sub(r"(\d+(?:\.\d+)?)%", r"\1/100", expr)     # 50% -> 50/100
    expr = expr.replace("*", r" \times ")
    return re.sub(r"\s+", " ", expr).strip()


def _escape_dollars(text):
    return re.sub(r"(?<!\\)\$", r"\\$", text)


def _visible_result_end(body, start, result):
    """End of the visible copy of ``result`` that follows an annotation."""
    match = re.match(r"\s*\$?\s*([\d][\d,]*(?:\.\d+)?)", body[start:])
    if match and match.group(1).replace(",", "") == result.replace(",", ""):
        return start + match.end()
    return start


def _visible_lhs_start(body, end, expr, floor):
    """Start of the visible arithmetic ending right before ``= <<...>>``.

    First tries the last place, in the same line, where the expression's first
    operand is written (handles units inside, e.g. ``78 * 2 kgs = ``); falls back
    to the run of digits/operators just before the ``=``.
    """
    eq = EQUALS_BEFORE.search(body[:end])
    if eq is None:
        return None
    before = body[: eq.start()]
    line_start = max(floor, before.rfind("\n") + 1, eq.start() - MAX_LHS_CHARS)
    first = FIRST_OPERAND.search(expr.replace(",", ""))
    if first:
        number = first.group(0).lstrip("0") or "0"
        hits = [m.start() for m in re.finditer(rf"(?<![\d.]){re.escape(number)}(?![\d])",
                                               before[line_start:].replace(",", "\0"))]
        if hits:
            # Walk back to the earliest copy that still belongs to this
            # expression, e.g. the first 100 in "100+100+100+80" -- but stop
            # at punctuation or prose ("After buying 20 marbles, he had 20+50").
            best = hits[-1]
            for h in reversed(hits[:-1]):
                seg = before[line_start + h : line_start + best]
                if re.search(r"[,.;:!?]\s", seg) or len(re.findall(r"[A-Za-z]{2,}", seg)) > 3:
                    break
                best = h
            start = line_start + best
            if start > floor and body[start - 1] == "$":   # keep "$56/8" together
                start -= 1
            return start
    lhs = VISIBLE_LHS.search(before)
    if lhs is None:
        return eq.start()
    start = lhs.start()
    while start < eq.start() and before[start] in LEADING_JUNK:
        start += 1
    if not re.search(r"\d", before[start:]):
        return eq.start()
    return start


# Unannotated arithmetic such as "5 seconds x 7 bottles = 35" or "$4-$2 = $2.00".
_NUM = r"\$?(?:\d[\d,]*(?:\.\d+)?|\.\d+)%?"          # also ".20"
_UNIT = r"(?:\s+[A-Za-z]+){0,2}"
_OP = r"\s*(?:[-+*/×÷]|\s[xX]\s)\s*"
PLAIN_EQUATION = re.compile(
    rf"(?<![\w.$])(?P<lhs>\(?{_NUM}\)?{_UNIT}(?:{_OP}\(?{_NUM}\)?{_UNIT})+)"
    rf"\s*=\s*\$?(?P<res>\d[\d,]*(?:\.\d+)?)(?![\d])"
)


def _evaluate(lhs):
    """Numeric value of visible arithmetic, or None if it is not plain arithmetic."""
    expr = re.sub(r"[A-Za-z]{2,}", " ", lhs)            # drop unit words
    expr = re.sub(r"\s[xX]\s", "*", f" {expr} ").replace("×", "*").replace("÷", "/")
    expr = expr.replace("$", "").replace(",", "")
    expr = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", expr)
    if not re.fullmatch(r"[\d.+\-*/()\s]+", expr):
        return None, None
    try:
        return eval(expr, {"__builtins__": {}}), re.sub(r"\s+", "", expr)  # digits/operators only
    except Exception:
        return None, None


def convert_plain_equations(text):
    """Turn *verified* unannotated equations in ``text`` into ``$...$`` formulas.

    An equation is converted only if its left side evaluates to its stated
    result, so prose that happens to contain "=" is left alone.
    Returns ``(text_with_escaped_dollars_and_formulas, n_converted)``.
    """
    pieces, cursor, count = [], 0, 0
    for m in PLAIN_EQUATION.finditer(text):
        value, expr = _evaluate(m.group("lhs"))
        result = float(m.group("res").replace(",", ""))
        if value is None or abs(value - result) > 1e-6 * max(1.0, abs(result)):
            continue
        pieces.append(_escape_dollars(text[cursor:m.start()]))
        pieces.append(f"${expr_to_latex(expr)}={expr_to_latex(m.group('res'))}$")
        cursor = m.end()
        count += 1
    pieces.append(_escape_dollars(text[cursor:]))
    return "".join(pieces), count


def annotate_to_reasoning(body):
    """Rewrite a GSM8K solution body as ``$...$``-formula reasoning text.

    Returns ``(reasoning, n_formulas)``.
    """
    pieces, cursor, count = [], 0, 0
    for match in ANNOTATION.finditer(body):
        expr, result = match.group("expr"), match.group("res").strip()
        if not expr.strip() or not result:
            continue
        lhs_start = _visible_lhs_start(body, match.start(), expr, cursor)
        start = match.start() if lhs_start is None else max(lhs_start, cursor)
        end = _visible_result_end(body, match.end(), result)
        plain, n = convert_plain_equations(body[cursor:start])
        pieces.append(plain)
        count += n
        if pieces[-1] and not pieces[-1][-1].isspace():
            pieces.append(" ")
        pieces.append(f"${expr_to_latex(expr)}={expr_to_latex(result)}$")
        cursor = end
        count += 1
    plain, n = convert_plain_equations(body[cursor:])
    pieces.append(plain)
    count += n
    reasoning = "".join(pieces)
    reasoning = re.sub(r"<<[^<>]*>>", "", reasoning)  # malformed leftovers
    return reasoning, count
