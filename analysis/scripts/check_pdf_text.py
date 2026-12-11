#!/usr/bin/env python3
"""Check the text read back out of the submission PDF against ``manuscript/main.md``.

A PDF that compiles is not a PDF that carries the manuscript: pdfLaTeX can drop a character its font
lacks with only a log line, and a table cell can run off the page. So the PDF built by
``submission/build.sh`` is read back with ``pdftotext`` and checked:

1. **Words.** Every word of the manuscript (abstract, body, statements, appendices, reference
   entries, table cells and captions) occurs in the PDF at least as often as in ``main.md``. The
   comparison is of multisets of words, not of word order, because ``pdftotext`` reads a table one
   line at a time across all its columns. Words are compared after the normalisations that the
   typesetting itself makes, listed in :func:`words`; math is left out (its extraction is not text),
   and so is Japanese, which the Type 1 CJK fonts set without a Unicode map (it is checked by eye on
   the rendered page).
2. **Numbers.** Every text of the ledger ``manuscript/numbers.toml`` occurs in the PDF.
3. **Floats and sections.** The number LaTeX gave each table and figure (from ``main.aux``) is the
   label the caption carries in ``main.md`` ("Table A1"), because the prose cites them by number.
4. **Log.** No undefined citation or reference, and no line set more than 10 pt too wide.

``--self-test`` checks the checker: it removes one sentence, one table cell, one number and one
reference title from the extracted text in turn, and requires each mutant to fail.

Exit status: 0 when every check passes, 1 when one fails, 2 when the check could not be run.
Usage: python analysis/scripts/check_pdf_text.py build/submission [--self-test]
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_numbers import load_ledger  # noqa: E402
from check_refs import CITE  # noqa: E402
from make_latex import CAPTION, CJK, parse  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OVERFULL_LIMIT_PT = 10.0

QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})


def normalise(text: str) -> str:
    """The changes that typesetting and extraction make to characters, applied to both sides.

    Ligatures are expanded (NFKC); accents are dropped, because the template's OT1 encoding builds
    "\u0161" from "s" and a spacing caron that pdftotext returns as two characters; quotes are made
    straight (pandoc sets curly ones); "_" becomes a space, because OT1 sets it as a rule that
    pdftotext reads as nothing; "DOI:" is separated from the identifier, where a line may break.
    """
    text = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn" and not 0x02C6 <= ord(ch) <= 0x02DD)
    text = CJK.sub(" ", text.translate(QUOTES).replace("_", " "))
    # A DOI may break after a full stop, where pdftotext puts a space.
    text = re.sub(r"(DOI:\S*?\.)[ \t]+(?=\d)", r"\1", text)
    return text.replace("DOI:", "DOI: ")


def words(text: str) -> Counter[str]:
    """Multiset of words after :func:`normalise`.

    Hyphens are removed and the parts joined, on both sides, because pdftotext drops a hyphen at the
    end of a line whether TeX inserted it or the text has it ("anytime-valid" broken after the
    hyphen comes back as "anytimevalid"). Dashes and slashes separate words; punctuation at the ends
    of a word is dropped; brackets and parentheses separate words. Words without a letter or digit
    are not counted.
    """
    text = re.sub(r"-\n", "", normalise(text))
    text = re.sub(r"(?<=\w)[\-\u2010](?=\w)", "", text)
    text = re.sub(r"[\-\u2010\u2013\u2014/()\[\]{}|*]", " ", text)
    out: Counter[str] = Counter()
    for w in text.split():
        w = w.strip(".,;:!?\"'")
        if re.search(r"[A-Za-z0-9]", w):
            out[w] += 1
    return out


def manuscript_text(md: str) -> str:
    """The words of main.md that the PDF must carry, with markup and math taken out."""
    doc = parse(md)
    parts = [doc.title, doc.abstract, " ".join(doc.keywords).replace("\N{MIDDLE DOT}", " ")]
    for chunk in (doc.body, doc.appendices):
        parts.append(chunk)
    parts += [f"{label}. {text}" for label, text in doc.statements]
    parts += [b.text for b in doc.references]
    text = "\n".join(parts)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$\$.*?\$\$|\$[^$\n]+\$", " ", text, flags=re.DOTALL)
    text = CITE.sub(" ", text)
    text = re.sub(r"(?m)^!\[[^\]]*\]\([^)]*\)$", " ", text)
    # Heading numbers are set by LaTeX from its counters (make_latex.py checks they agree). The
    # template sets the caption labels as "Table 1" and "Fig. 1".
    text = re.sub(r"(?m)^#{2,3} ", "", text)
    text = re.sub(r"(?m)^\*Figure (\d+)\.\*", r"Fig. \1", text)
    text = re.sub(r"(?m)^\|[-:| ]+\|$", " ", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"```", " ", text)
    text = CJK.sub(" ", text)
    return text


def check_words(md_text: str, pdf_text: str) -> list[str]:
    need, have = words(md_text), words(pdf_text)
    missing = {w: n - have[w] for w, n in need.items() if have[w] < n}
    return [f"[WORD] {w!r} occurs {need[w]}x in main.md, {have[w]}x in the PDF" for w in sorted(missing)]


def check_ledger(pdf_text: str) -> list[str]:
    """Each ledger text occurs in the PDF; math in a ledger text is skipped, the text around it is not."""
    # A line break after an explicit hyphen keeps the hyphen; other line breaks are spaces; a page
    # break stays as a form feed.
    flat = re.sub(r"[ \t\n]+", " ", normalise(pdf_text).replace("-\n", "-"))
    flat = re.sub(r" ?\f ?", "\f", flat)
    problems = []
    for key, entry in load_ledger(REPO / "manuscript" / "numbers.toml").get("n", {}).items():
        text = CITE.sub(" ", entry["text"])
        for segment in re.split(r"\$[^$]*\$", text):
            segment = re.sub(r"\s+", " ", normalise(segment.replace("*", ""))).strip()
            if segment and not found_across_pages(segment, flat):
                problems.append(f"[NUMBER] {key}: {segment!r} not found in the PDF")
    return problems


def found_across_pages(segment: str, flat: str) -> bool:
    """The segment occurs in one piece, or broken once by a page break.

    A sentence that runs over a page can be interrupted by a float set at the top of the next page,
    so the second part need not follow the page break directly: it must occur after it.
    """
    if segment in flat:
        return True
    parts = segment.split(" ")
    for k in range(1, len(parts)):
        head, tail = " ".join(parts[:k]), " ".join(parts[k:])
        for m in re.finditer(re.escape(head) + "\f", flat):
            if tail in flat[m.end() :]:
                return True
    return False


def check_floats(md: str, aux: str) -> list[str]:
    labels = {m.group(1): m.group(2) for m in re.finditer(r"\\newlabel\{((?:tab|fig):[^}]+)\}\{\{([^}]*)\}", aux)}
    problems = []
    for line in md.splitlines():
        m = CAPTION.match(line)
        if m:
            key = f"{m.group(1).lower()[:3]}:{m.group(2)}"
            if labels.get(key) != m.group(2):
                problems.append(f"[FLOAT] {m.group(1)} {m.group(2)} was numbered {labels.get(key)!r} by LaTeX")
    return problems


def check_log(log: str) -> list[str]:
    problems = []
    for m in re.finditer(r"(Citation|Reference) `([^']+)' on page \d+ undefined", log):
        problems.append(f"[LOG] undefined {m.group(1).lower()} {m.group(2)}")
    for m in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*lines (\d+)", log):
        if float(m.group(1)) > OVERFULL_LIMIT_PT:
            problems.append(f"[LOG] line {m.group(2)} of main.tex is {m.group(1)} pt too wide")
    if "Missing character" in log:
        problems.append("[LOG] a character was missing from its font")
    return problems


def run(build: Path, pdf_text: str | None = None) -> list[str]:
    md = (REPO / "manuscript" / "main.md").read_text(encoding="utf-8")
    if pdf_text is None:
        pdf_text = (build / "main.txt").read_text(encoding="utf-8")
    # The page number at the foot of each page interrupts a sentence that runs over the page; the
    # form feed is kept as the mark of the page break (check_ledger uses it).
    pdf_text = re.sub(r"\n\d+\n+\f", "\n\f", pdf_text)
    aux = (build / "main.aux").read_text(encoding="utf-8", errors="replace")
    log = (build / "main.log").read_text(encoding="utf-8", errors="replace")
    return (
        check_words(manuscript_text(md), pdf_text)
        + check_ledger(pdf_text)
        + check_floats(md, aux)
        + check_log(log)
    )


def self_test(build: Path) -> int:
    pdf_text = (build / "main.txt").read_text(encoding="utf-8")
    if run(build, pdf_text):
        print("[SELF-TEST] the unmutated PDF text does not pass; fix that first")
        return 1
    mutants = {
        "a sentence": "A common way to compare language models",
        "a table cell": "0.759 / 0.766",
        "a number": "1,159",
        "a reference title": "Inference for the Generalization Error",
    }
    failed = 0
    for what, needle in mutants.items():
        if needle not in pdf_text:
            print(f"[SELF-TEST] cannot mutate {what}: {needle!r} is not in the PDF text")
            failed += 1
            continue
        mutant = pdf_text.replace(needle, " ", 1)
        if run(build, mutant):
            print(f"[SELF-TEST] removing {what} is detected")
        else:
            print(f"[SELF-TEST] removing {what} ({needle!r}) is NOT detected")
            failed += 1
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("build", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    for name in ("main.txt", "main.aux", "main.log"):
        if not (args.build / name).exists():
            print(f"[NOT RUN] {args.build / name} does not exist", file=sys.stderr)
            return 2
    if args.self_test:
        return self_test(args.build)
    problems = run(args.build)
    for p in problems:
        print(p)
    print(f"check_pdf_text: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]
    sys.exit(main())
