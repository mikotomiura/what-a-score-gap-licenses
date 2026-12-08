"""Check every number quoted in the manuscript against the primary records.

The ledger (``manuscript/numbers.toml``) maps a key to an expression evaluated over a
primary file in ``data/raw/`` and to the exact text the manuscript prints. This script

1. evaluates each expression, formats the result and compares it with the ledger text
   (a mismatch means the ledger or the primary changed);
2. requires each ledger text to occur in the manuscript at least once;
3. removes every ledger text and every allowed token from the manuscript and fails on any
   numeral left over, so that a number cannot enter the text without a source.

Exit status: 0 when all three hold, 1 otherwise, 2 when a check could not be run.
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


def evaluate(ledger: dict[str, Any], data_root: Path) -> list[str]:
    @cache
    def load(rel: str) -> Any:
        return json.loads((data_root / rel).read_text(encoding="utf-8"))

    def glob(pattern: str) -> list[Any]:
        paths = sorted(data_root.glob(pattern))
        if not paths:
            raise FileNotFoundError(f"no file matches {pattern}")
        return [load(p.relative_to(data_root).as_posix()) for p in paths]

    env = {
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
    }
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


NUMERAL = re.compile(r"\d")


def residual_numerals(text: str, ledger: dict[str, Any]) -> list[str]:
    # strip fenced/inline code and HTML comments: they are not prose numbers
    body = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    body = re.sub(r"`[^`]*`", " ", body)
    allow = ledger.get("allow", {})
    patterns = [re.compile(p) for p in allow.get("patterns", [])]
    for pat in patterns:
        body = pat.sub(" ", body)
    texts = sorted(
        {e["text"] for e in ledger.get("n", {}).values()} | set(allow.get("tokens", [])), key=len, reverse=True
    )
    for t in texts:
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
    problems += residual_numerals(text, ledger)

    for p in problems:
        print(p)
    print(f"checked {len(entries)} ledger entries; {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
