"""Tests for analysis/scripts/make_latex.py (the submission source built from main.md).

The parts that do not need pandoc (parsing, citation order and replacement, heading numbers, the
character and math guards, column widths) run everywhere. The tests that build the whole source
need pandoc 3.9 and are skipped without it (run them with
``uv run --no-project --with pypandoc-binary==1.17 --with pytest python -m pytest -q analysis/tests``).
Every mutation asserts that the bytes actually changed.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "analysis" / "scripts"))
SPEC = importlib.util.spec_from_file_location("make_latex", REPO / "analysis" / "scripts" / "make_latex.py")
assert SPEC is not None and SPEC.loader is not None
make_latex = importlib.util.module_from_spec(SPEC)
sys.modules["make_latex"] = make_latex  # dataclasses look the module up while the class is built
SPEC.loader.exec_module(make_latex)

MAIN = REPO / "manuscript" / "main.md"


def _pandoc() -> str | None:
    try:
        return make_latex.pandoc_path()
    except (make_latex.BuildError, OSError):
        return None


PANDOC = _pandoc()
needs_pandoc = pytest.mark.skipif(PANDOC is None, reason="pandoc 3.9 not available")


def mutated(tmp_path: Path, old: str, new: str) -> Path:
    raw = MAIN.read_text(encoding="utf-8")
    assert raw.count(old) >= 1, f"anchor {old!r} not in main.md"
    out = tmp_path / "main.md"
    out.write_bytes(raw.replace(old, new, 1).encode("utf-8"))
    assert out.read_bytes() != MAIN.read_bytes()
    return out


# ------------------------------------------------------------------ citations


def test_cite_order_is_first_appearance_and_covers_every_entry() -> None:
    doc = make_latex.parse(MAIN.read_text(encoding="utf-8"))
    order = make_latex.cite_order(doc)
    assert sorted(order) == sorted(b.number for b in doc.references)
    assert len(order) == len(set(order))
    first_body_cite = make_latex.CITE.search(doc.body)
    assert first_body_cite is not None
    assert order[0] == int(first_body_cite.group(1).split(", ")[0])


def test_replace_citations_single_list_and_range() -> None:
    known = {5, 7, 8, 9, 10}
    out = make_latex.replace_citations("a [5], b [7, 9] and c [8]–[10].", known)
    assert out == r"a \cite{r5}, b \cite{r7,r9} and c \cite{r8,r9,r10}."


def test_replace_citations_skips_math_and_code() -> None:
    out = make_latex.replace_citations("$[0, 1]$ and `[3]` but [3]", {3})
    assert out == r"$[0, 1]$ and `[3]` but \cite{r3}"


def test_unknown_citation_stops() -> None:
    with pytest.raises(make_latex.BuildError, match="no reference entry"):
        make_latex.replace_citations("see [4]", {3})


def test_bare_url_becomes_autolink_without_trailing_punctuation() -> None:
    out = make_latex.replace_citations("(https://example.org/a). Next https://x.org.", set())
    assert out == "(<https://example.org/a>). Next <https://x.org>."


# ------------------------------------------------------------------ structure


def test_heading_number_mismatch_stops() -> None:
    with pytest.raises(make_latex.BuildError, match="LaTeX will number it 2"):
        make_latex.number_check(2, "3 Something", [1, 0], appendix=False)
    with pytest.raises(make_latex.BuildError, match="LaTeX will number it B"):
        make_latex.number_check(2, "Appendix C Something", [1, 0], appendix=True)
    with pytest.raises(make_latex.BuildError, match="A.2"):
        make_latex.number_check(3, "A.3 Something", [1, 1], appendix=True)


def test_statement_without_label_stops(tmp_path: Path) -> None:
    path = mutated(tmp_path, "*Funding.* No external", "No external")
    with pytest.raises(make_latex.BuildError, match="italic label"):
        make_latex.parse(path.read_text(encoding="utf-8"))


def test_unexpected_reference_line_stops(tmp_path: Path) -> None:
    path = mutated(tmp_path, "\n- [28] ", "\nStray text.\n- [28] ")
    with pytest.raises(make_latex.BuildError, match="unexpected line in References"):
        make_latex.parse(path.read_text(encoding="utf-8"))


def test_undeclared_character_stops() -> None:
    with pytest.raises(make_latex.BuildError, match="U\\+2264"):
        make_latex.check_characters("a \N{LESS-THAN OR EQUAL TO} b")
    make_latex.check_characters("\\begin{CJK}{UTF8}{ipxm}\n日目\n\\end{CJK}")  # Japanese inside CJK is fine


def test_literal_dollar_stops() -> None:
    with pytest.raises(make_latex.BuildError, match="not read as math"):
        make_latex.check_math(r"labels \$t\_B = \$ the foil")


def test_column_widths_fill_the_line_and_rotate_only_wide_tables() -> None:
    narrow = [["Row", "Score"], ["L0", "accuracy, outputs independent"], ["L1", "anchor"]]
    widths, wide = make_latex.column_widths(narrow)
    assert not wide and abs(sum(widths) - 1) < 1e-9
    numbers = [["M", *(f"c{k}" for k in range(7))], ["qwen3:1.7b", *(["0.413 [0.378, 0.447]"] * 7)]]
    widths, wide = make_latex.column_widths(numbers)
    assert wide and abs(sum(widths) - 1) < 1e-9


# ------------------------------------------------------------------ the whole build


@needs_pandoc
def test_build_has_every_float_reference_and_no_email(tmp_path: Path) -> None:
    tex, mapping, floats = make_latex.build(MAIN, REPO / "CITATION.cff", None, PANDOC)
    doc = make_latex.parse(MAIN.read_text(encoding="utf-8"))
    assert [n for n, _ in mapping] == make_latex.cite_order(doc)
    assert [k for _, k in mapping] == list(range(1, len(doc.references) + 1))
    assert tex.count("\\bibitem{") == len(doc.references)
    assert "Reference numbers are permanent identifiers" not in tex
    assert make_latex.EMAIL_PLACEHOLDER in tex and "@" not in tex.split("\\begin{document}")[1].split("\\abstract")[0]
    labels = {(f.kind, f.label) for f in floats}
    for line in MAIN.read_text(encoding="utf-8").splitlines():
        m = make_latex.CAPTION.match(line)
        if m:
            assert (m.group(1).lower(), m.group(2)) in labels
    for name in ("e1_summary", "e1_named", "policy_families"):
        assert f"% table: {name}" in tex
    assert "\\def" not in tex.split("\\begin{document}")[1]


@needs_pandoc
def test_email_is_only_set_when_given() -> None:
    tex, _, _ = make_latex.build(MAIN, REPO / "CITATION.cff", "someone@example.org", PANDOC)
    assert "\\email{someone@example.org}" in tex
    assert make_latex.EMAIL_PLACEHOLDER not in tex


@needs_pandoc
def test_list_like_cell_stays_inline() -> None:
    (out,) = make_latex.pandoc_fragments(["(1)"], PANDOC)
    assert out == "(1)"
    (out,) = make_latex.pandoc_fragments(["1. not a list"], PANDOC)
    assert "enumerate" not in out
