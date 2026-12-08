"""Check every number quoted in the manuscript against the primary records.

The ledger (``manuscript/numbers.toml``) maps a key to an expression evaluated over a
primary file in ``data/raw/`` and to the exact text the manuscript prints. This script

1. evaluates each expression, formats the result and compares it with the ledger text
   (a mismatch means the ledger or the primary changed);
2. requires each ledger text to occur in the manuscript at least once;
3. for each table entry ``[t.<name>]``, evaluates the expression into rows of cells and
   requires the body of the Markdown table that follows ``<!-- table: <name> -->`` in the
   manuscript to equal them cell by cell (row count included);
4. removes every checked table body, the reference list, every ledger text and every allowed token from the
   manuscript and fails on any numeral left over, so that a number cannot enter the text
   without a source.

Exit status: 0 when all four hold, 1 otherwise, 2 when a check could not be run.
Only the standard library is used.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tomllib
from functools import cache
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
MINUS = "\N{MINUS SIGN}"


# --------------------------------------------------------------------------- helpers
def cp_upper(k: int, n: int, level: float = 0.95) -> float:
    """One-sided Clopper-Pearson upper bound for k successes in n trials."""
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    target = 1.0 - level
    for _ in range(200):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def cp_lower(k: int, n: int, level: float = 0.95) -> float:
    """One-sided Clopper-Pearson lower bound."""
    return 1.0 - cp_upper(n - k, n, level)


def binom_cdf(k: int, n: int, p: float) -> float:
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 1.0 if k >= n else 0.0
    total = 0.0
    lp, lq = math.log(p), math.log1p(-p)
    for i in range(k + 1):
        total += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq)
    return min(total, 1.0)


def mcse(p: float, n: int) -> float:
    return math.sqrt(p * (1.0 - p) / n)


def fmt(value: Any, spec: str) -> str:
    """Format with a str.format spec; a leading '+' is kept, '-' becomes U+2212."""
    if spec == "str":
        out = str(value)
    else:
        out = format(value, spec)
    return out.replace("-", MINUS)


# --------------------------------------------------------------------------- ledger
def load_ledger(path: Path) -> dict[str, Any]:
    with path.open("rb") as fh:
        return tomllib.load(fh)


SHORT_NAMES = {"qwen3:4b-q4_K_M": "qwen3:4b"}


def short(model: str) -> str:
    """Display name of a model in tables (the quantisation tag is stated once in the text)."""
    return SHORT_NAMES.get(model, model)


WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def word(n: int) -> str:
    """English word for a small count (the manuscript writes counts below 13 as words)."""
    if isinstance(n, bool) or not isinstance(n, int) or not 0 <= n < len(WORDS):
        raise ValueError(f"no word for {n!r}")
    return WORDS[n]


def abbr(model: str) -> str:
    """Compact label for pair columns: qwen3 sizes by size, the other two by family."""
    if model.startswith("qwen3:"):
        return short(model).removeprefix("qwen3:")
    return {"llama3.1:8b": "llama", "gemma2:9b": "gemma"}[model]


def make_env(data_root: Path) -> dict[str, Any]:
    @cache
    def load(rel: str) -> Any:
        return json.loads((data_root / rel).read_text(encoding="utf-8"))

    def glob(pattern: str) -> list[Any]:
        paths = sorted(data_root.glob(pattern))
        if not paths:
            raise FileNotFoundError(f"no file matches {pattern}")
        return [load(p.relative_to(data_root).as_posix()) for p in paths]

    return {
        "load": load,
        "glob": glob,
        "cp_upper": cp_upper,
        "cp_lower": cp_lower,
        "mcse": mcse,
        "math": math,
        "min": min,
        "max": max,
        "sum": sum,
        "len": len,
        "abs": abs,
        "sorted": sorted,
        "str": str,
        "set": set,
        "all": all,
        "any": any,
        "zip": zip,
        "enumerate": enumerate,
        "list": list,
        "tuple": tuple,
        "dict": dict,
        "next": next,
        "f": fmt,
        "short": short,
        "abbr": abbr,
        "word": word,
    }


def evaluate(ledger: dict[str, Any], data_root: Path) -> list[str]:
    env = make_env(data_root)
    load = env["load"]
    errors = []
    for key, entry in ledger.get("n", {}).items():
        try:
            d = load(entry["file"]) if "file" in entry else None
            value = eval(entry["expr"], {"__builtins__": {}, **env, "d": d})  # the ledger is part of this repository
            got = fmt(value, entry.get("fmt", "str"))
        except Exception as exc:  # noqa: BLE001 (report and continue: every entry is checked)
            errors.append(f"[ERROR] {key}: {type(exc).__name__}: {exc}")
            continue
        if got != entry["text"]:
            errors.append(f"[MISMATCH] {key}: primary gives {got!r}, ledger text is {entry['text']!r}")
    return errors


TABLE_MARKER = re.compile(r"<!-- table: ([\w-]+) -->")


def table_body(text: str, name: str) -> tuple[list[list[str]], tuple[int, int]] | None:
    """Cells and character span of the body of the table that follows the marker, or None."""
    m = re.search(r"<!-- table: " + re.escape(name) + r" -->", text)
    if m is None:
        return None
    lines = text[m.end() :].split("\n")
    offset = m.end()
    i = 0
    while i < len(lines) and not lines[i].strip():
        offset += len(lines[i]) + 1
        i += 1
    block = []
    while i + len(block) < len(lines) and lines[i + len(block)].lstrip().startswith("|"):
        block.append(lines[i + len(block)])
    if len(block) < 2:
        return None
    start = offset + len(block[0]) + 1 + len(block[1]) + 1  # body starts after header and separator
    body = block[2:]
    end = start + sum(len(line) + 1 for line in body)
    cells = [[c.strip() for c in line.strip().strip("|").split("|")] for line in body]
    return cells, (start, min(end, len(text)))


def check_tables(ledger: dict[str, Any], text: str, data_root: Path) -> tuple[list[str], list[tuple[int, int]]]:
    env = make_env(data_root)
    problems: list[str] = []
    spans: list[tuple[int, int]] = []
    for name, entry in ledger.get("t", {}).items():
        found = table_body(text, name)
        if found is None:
            problems.append(f"[TABLE] {name}: no Markdown table follows <!-- table: {name} --> in the manuscript")
            continue
        cells, span = found
        spans.append(span)
        try:
            d = env["load"](entry["file"]) if "file" in entry else None
            rows = eval(entry["rows"], {"__builtins__": {}, **env, "d": d})  # the ledger is part of this repository
            rows = [[str(c) for c in row] for row in rows]
        except Exception as exc:  # noqa: BLE001
            problems.append(f"[ERROR] table {name}: {type(exc).__name__}: {exc}")
            continue
        if len(rows) != len(cells):
            problems.append(f"[TABLE] {name}: primary gives {len(rows)} rows, manuscript has {len(cells)}")
            continue
        for i, (want, got) in enumerate(zip(rows, cells, strict=True), 1):
            if want != got:
                problems.append(f"[TABLE] {name} row {i}: primary gives {want!r}, manuscript has {got!r}")
    for m in TABLE_MARKER.finditer(text):
        if m.group(1) not in ledger.get("t", {}):
            problems.append(f"[TABLE] {m.group(1)}: marker in the manuscript has no [t.{m.group(1)}] in the ledger")
    return problems, spans


def blank(text: str, spans: list[tuple[int, int]]) -> str:
    """Replace each span by newlines only, so that line numbers of the rest are kept."""
    out = text
    for a, b in sorted(spans, reverse=True):
        out = out[:a] + "\n" * out[a:b].count("\n") + out[b:]
    return out


NUMERAL = re.compile(r"\d")


def residual_numerals(text: str, ledger: dict[str, Any]) -> list[str]:
    # strip fenced/inline code and HTML comments: they are not prose numbers
    body = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    body = re.sub(r"`[^`]*`", " ", body)
    allow = ledger.get("allow", {})
    patterns = [re.compile(p) for p in allow.get("patterns", [])]
    texts = sorted(
        {e["text"] for e in ledger.get("n", {}).values()} | set(allow.get("tokens", [])), key=len, reverse=True
    )
    # Three passes: phrase texts (containing a letter) first, since a phrase may contain a task or
    # model name that a pattern would remove; then the patterns; then the purely numeric texts, so
    # that a short number such as "8" cannot cut into a model name such as llama3.1:8b.
    phrases = [t for t in texts if re.search(r"[^\W\d_]", t)]
    numbers = [t for t in texts if t not in phrases]
    for t in phrases:
        body = re.sub(r"(?<![\d.,])" + re.escape(t) + r"(?![\d]|[.,]\d)", " ", body)
    for pat in patterns:
        body = pat.sub(" ", body)
    for t in numbers:
        # a ledger text counts only as a whole token, not inside a longer number
        body = re.sub(r"(?<![\d.,])" + re.escape(t) + r"(?![\d]|[.,]\d)", " ", body)
    left = []
    for lineno, line in enumerate(body.splitlines(), 1):
        for m in re.finditer(r"[\d][\d.,]*", line):
            tok = m.group(0).rstrip(".,")
            if NUMERAL.search(tok):
                left.append(f"[UNSOURCED] line {lineno}: {tok!r} in: {line.strip()[:100]}")
    return left


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ledger", type=Path, default=REPO / "manuscript" / "numbers.toml")
    ap.add_argument("--manuscript", type=Path, default=REPO / "manuscript" / "main.md")
    ap.add_argument("--data-root", type=Path, default=REPO / "data" / "raw")
    args = ap.parse_args(argv)

    try:
        ledger = load_ledger(args.ledger)
        text = args.manuscript.read_text(encoding="utf-8")
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(f"[NOT RUN] {exc}", file=sys.stderr)
        return 2

    entries = ledger.get("n", {})
    if not entries:
        print("[NOT RUN] the ledger has no entries", file=sys.stderr)
        return 2

    problems = evaluate(ledger, args.data_root)
    for key, entry in entries.items():
        if entry["text"] not in text:
            problems.append(f"[UNUSED] {key}: {entry['text']!r} does not occur in the manuscript")
    table_problems, spans = check_tables(ledger, text, args.data_root)
    problems += table_problems
    # The reference list holds bibliographic numbers (years, pages, identifiers); it is checked
    # against the central bibliography by check_refs.py, not here.
    refs = re.search(r"(?m)^## References\s*$", text)
    if refs:
        spans.append((refs.start(), len(text)))
    problems += residual_numerals(blank(text, spans), ledger)

    for p in problems:
        print(p)
    n_tables = len(ledger.get("t", {}))
    print(f"checked {len(entries)} ledger entries and {n_tables} tables; {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    # A report can contain characters the console encoding lacks (an en dash under cp932).
    # Without this the print raises, and the traceback exits 1 as if a problem had been found.
    sys.stdout.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]
    sys.exit(main())
