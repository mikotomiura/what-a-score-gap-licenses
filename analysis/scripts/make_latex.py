#!/usr/bin/env python3
"""Build the LaTeX source of the journal submission from ``manuscript/main.md``.

There is deliberately no second manuscript. ``manuscript/main.md`` is the only text that
``check_numbers.py`` and ``check_refs.py`` read, so the submission source is a derived artefact:
this script makes a small, mechanical, deterministic transformation into the Springer Nature
journal template (``submission/template/sn-jnl.cls``, vendored byte for byte, see
``VENDORED.json``) and nothing else. It stops rather than emit a source it could not transform as
intended.

What it changes, and why:

1. The level-one heading becomes ``\\title``; the author block is read from ``CITATION.cff``. The
   e-mail address is never stored in the repository: it is given with ``--email`` at the time of
   submission, and without it the page carries a visible placeholder.
2. ``## Abstract`` becomes ``\\abstract``, and the ``**Keywords:**`` line becomes ``\\keywords``.
3. Section numbers are taken off the headings and left to LaTeX. The build stops if a number in
   ``main.md`` is not the one LaTeX will assign, because the prose cites sections by number.
   Appendices are lettered by the template; the table and figure counters restart in each.
4. ``## Statements and Declarations`` goes to the back matter, one ``\\bmhead`` per statement.
5. Figures (``![Figure n](figures/fign.png)`` and the ``*Figure n.*`` caption after it) and tables
   (a pipe table and the ``*Table n.*`` caption after it) become floats with ``\\caption``. The
   caption label is taken off and LaTeX numbers the float; ``check_pdf_text.py`` compares the
   numbers LaTeX assigned (from the ``.aux`` file) with the labels in ``main.md``.
6. Citations ``[n]`` are permanent identifiers of the author's central bibliography and are not
   consecutive. They are found with the same pattern and the same exclusions as ``check_refs.py``
   and become ``\\cite``; the reference list becomes ``thebibliography`` in order of first
   citation, so LaTeX numbers the references consecutively. The paragraph of ``main.md`` that
   explains the permanent numbers is left out of the submission. ``citation-map.tsv`` in the
   output records the old and the new number of every reference.
7. A fenced code block that contains Japanese is set inside a ``CJK`` environment (``CJKutf8``
   with the IPAex Type 1 fonts), so that pdfLaTeX can set it. Other non-ASCII characters are
   declared in the preamble; any character that is not declared stops the build.

Everything else is converted by pandoc (``--from markdown``), whose version is pinned.

Usage:
    uv run --no-project --with pypandoc-binary==1.17 python analysis/scripts/make_latex.py --out build/submission
    ... --email someone@example.org   (only when building the file that is uploaded)
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_refs import CITE  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
PANDOC_VERSION = "3.9"
EMAIL_PLACEHOLDER = r"\textit{[e-mail address to be added at submission]}"
FRAGMENT_SEP = "ZZFRAGMENTSEPARATORZZ"
FRAGMENT_LEAD = "ZZFRAGMENTLEADZZ"

#: Non-ASCII characters outside the Japanese block, with what pdfLaTeX sets for each. The
#: characters with an empty value are handled by ``inputenc`` itself.
UNICODE_MAP = {
    "\N{MINUS SIGN}": r"\ensuremath{-}",
    "\N{MULTIPLICATION SIGN}": r"\ensuremath{\times}",
    "\N{RIGHTWARDS ARROW}": r"\ensuremath{\rightarrow}",
    "\N{GREEK SMALL LETTER ALPHA}": r"\ensuremath{\alpha}",
    "\N{MIDDLE DOT}": r"\textperiodcentered{}",
    "\N{EN DASH}": "",
    "\N{EM DASH}": "",
    "\N{SECTION SIGN}": "",
    "\N{LATIN SMALL LETTER S WITH CARON}": "",
}
CJK = re.compile(r"[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]")

#: Spans that check_refs.py does not search for citations (comments, math, inline code), plus fenced
#: code blocks.
PROTECTED = re.compile(r"<!--.*?-->|```.*?```|\$\$[\s\S]*?\$\$|\$[^$\n]+\$|`[^`]*`", re.DOTALL)


class BuildError(Exception):
    """The source could not be transformed as intended."""


# --------------------------------------------------------------------------------------------
# Parsing main.md


@dataclass
class Bib:
    number: int
    text: str  # markdown of the entry, without the "[n] " prefix


@dataclass
class Document:
    title: str
    keywords: list[str]
    abstract: str
    body: str  # markdown from "## 1 ..." up to "## Statements and Declarations"
    statements: list[tuple[str, str]]  # (label, markdown text)
    appendices: str  # markdown from "## Appendix A ..." up to "## References"
    references: list[Bib] = field(default_factory=list)


def _section(text: str, start: str, end: str) -> str:
    i = text.find(start)
    j = text.find(end, i + 1) if i >= 0 else -1
    if i < 0 or j < 0:
        raise BuildError(f"cannot find the section between {start!r} and {end!r}")
    return text[i:j]


def parse(text: str) -> Document:
    first = text.split("\n", 1)[0]
    if not first.startswith("# "):
        raise BuildError("the first line of main.md is not the level-one title")
    kw = re.search(r"(?m)^\*\*Keywords:\*\* (.+)$", text)
    if kw is None:
        raise BuildError("no **Keywords:** line")
    keywords = [k.strip() for k in kw.group(1).split("\N{MIDDLE DOT}")]
    abstract = _section(text, "## Abstract\n", "\n## 1 ")[len("## Abstract\n") :].strip()
    body = _section(text, "## 1 ", "\n## Statements and Declarations\n")
    stm = _section(text, "## Statements and Declarations\n", "\n## Appendix A ")
    statements = []
    for para in re.split(r"\n\s*\n", stm[len("## Statements and Declarations\n") :].strip()):
        m = re.match(r"\*([^*]+?)\.\* (.+)$", para.strip(), re.DOTALL)
        if m is None:
            raise BuildError(f"a statement does not open with an italic label: {para[:60]!r}")
        statements.append((m.group(1), m.group(2)))
    appendices = _section(text, "## Appendix A ", "\n## References\n")
    refs_text = text[text.index("\n## References\n") + len("\n## References\n") :]
    references = []
    for line in refs_text.splitlines():
        m = re.match(r"- \[(\d+)\] (.+)$", line)
        if m:
            references.append(Bib(int(m.group(1)), m.group(2)))
        elif line.strip() and not line.startswith("Reference numbers are permanent identifiers"):
            raise BuildError(f"unexpected line in References: {line[:60]!r}")
    return Document(first[2:].strip(), keywords, abstract, body, statements, appendices, references)


# --------------------------------------------------------------------------------------------
# Citations


def cite_order(doc: Document) -> list[int]:
    """Permanent numbers in order of first citation (abstract, body, statements, appendices)."""
    order: list[int] = []
    stream = "\n".join([doc.abstract, doc.body, *(t for _, t in doc.statements), doc.appendices])
    for chunk in _unprotected(stream):
        for m in CITE.finditer(chunk):
            for n in _cite_numbers(m):
                if n not in order:
                    order.append(n)
    return order


def _unprotected(text: str) -> list[str]:
    out, pos = [], 0
    for m in PROTECTED.finditer(text):
        out.append(text[pos : m.start()])
        pos = m.end()
    out.append(text[pos:])
    return out


def _cite_numbers(m: re.Match[str]) -> list[int]:
    nums = [int(x) for x in m.group(1).split(", ")]
    if m.group(2):
        if len(nums) != 1 or int(m.group(2)) <= nums[0]:
            raise BuildError(f"malformed citation range {m.group(0)!r}")
        nums = list(range(nums[0], int(m.group(2)) + 1))
    return nums


def replace_citations(text: str, known: set[int]) -> str:
    """Replace every citation outside protected spans by a raw ``\\cite``."""

    def one(m: re.Match[str]) -> str:
        nums = _cite_numbers(m)
        missing = [n for n in nums if n not in known]
        if missing:
            raise BuildError(f"citation {m.group(0)!r} has no reference entry for {missing}")
        return r"\cite{" + ",".join(f"r{n}" for n in nums) + "}"

    def plain(chunk: str) -> str:
        # Bare http(s) URLs become pandoc autolinks; trailing sentence punctuation stays outside.
        chunk = re.sub(r"https?://[^\s<>]*[^\s<>.,;:)]", lambda u: f"<{u.group(0)}>", chunk)
        return CITE.sub(one, chunk)

    out, pos = [], 0
    for m in PROTECTED.finditer(text):
        out.append(plain(text[pos : m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(plain(text[pos:]))
    return "".join(out)


# --------------------------------------------------------------------------------------------
# pandoc


def pandoc_path() -> str:
    exe = shutil.which("pandoc")
    if exe is None:
        try:
            import pypandoc  # type: ignore[import-not-found]

            exe = pypandoc.get_pandoc_path()
        except Exception as exc:  # pragma: no cover - environment dependent
            raise BuildError(
                "pandoc not found; run with: uv run --no-project --with pypandoc-binary==1.17 python ..."
            ) from exc
    version = subprocess.run([exe, "--version"], capture_output=True, text=True, check=True).stdout.split()[1]
    if version != PANDOC_VERSION:
        raise BuildError(f"pandoc {version} found; this build is pinned to pandoc {PANDOC_VERSION}")
    return exe


def pandoc(markdown: str, exe: str) -> str:
    res = subprocess.run(
        [exe, "--from", "markdown-auto_identifiers", "--to", "latex", "--wrap=none"],
        input=markdown.encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        raise BuildError("pandoc failed: " + res.stderr.decode("utf-8", "replace"))
    return res.stdout.decode("utf-8").replace("\r\n", "\n")


def pandoc_fragments(fragments: list[str], exe: str) -> list[str]:
    """Convert single-paragraph fragments in one pandoc call; each must stay one paragraph."""
    if not fragments:
        return []
    for f in fragments:
        if "\n\n" in f.strip() or FRAGMENT_SEP in f:
            raise BuildError(f"fragment is not a single paragraph: {f[:60]!r}")
    # Each fragment is inline text (a cell, a caption, a title). A leading sentinel word keeps pandoc
    # from reading "(1)" or "1." at its start as a list, or "#" as a heading.
    joined = f"\n\n{FRAGMENT_SEP}\n\n".join(f"{FRAGMENT_LEAD} {f.strip()}" for f in fragments)
    out = [part.strip() for part in pandoc(joined, exe).split(FRAGMENT_SEP)]
    if len(out) != len(fragments):
        raise BuildError("pandoc changed the number of fragments")
    for k, part in enumerate(out):
        if not part.startswith(FRAGMENT_LEAD + " "):
            raise BuildError(f"pandoc did not keep a fragment inline: {fragments[k][:60]!r}")
        out[k] = part[len(FRAGMENT_LEAD) + 1 :]
    return out


def tidy(latex: str) -> str:
    """Post-process pandoc output for the template's best-practice rules."""
    # pandoc sets enumerate labels with \def. The template's default label is the same "1." form;
    # the "(1)" form is set with \renewcommand inside the environment (local to it), and the
    # template's optional argument gives the label width.
    latex = re.sub(r"\\def\\labelenumi\{\\arabic\{enumi\}\.\}\n?", "", latex)
    latex = latex.replace(
        "\\begin{enumerate}\n\\def\\labelenumi{(\\arabic{enumi})}",
        "\\begin{enumerate}[(0)]\n\\renewcommand{\\labelenumi}{(\\arabic{enumi})}",
    )
    if "\\def" in latex:
        raise BuildError("pandoc emitted a \\def that the build does not handle")

    # Let long paths in typewriter type break after a slash.
    def tt(m: re.Match[str]) -> str:
        return r"\texttt{" + m.group(1).replace("/", r"/\allowbreak{}") + "}"

    return re.sub(r"\\texttt\{([^{}]*)\}", tt, latex)


# --------------------------------------------------------------------------------------------
# Blocks of the body and the appendices


HEADING = re.compile(r"^(#{2,3}) (.+)$")
IMAGE = re.compile(r"^!\[(Figure (\d+))\]\(figures/(fig\d+)\.png\)$")
CAPTION = re.compile(r"^\*(Table|Figure) ([A-F]?\d+)\.\* (.+)$")
TABLE_MARKER = re.compile(r"^<!-- table: ([\w-]+) -->$")


@dataclass
class Float:
    kind: str  # "table" or "figure"
    label: str  # "1", "A1", ...
    caption: str  # markdown
    rows: list[list[str]] = field(default_factory=list)  # tables: header first
    image: str = ""  # figures: file stem
    marker: str = ""  # tables: name of the <!-- table: --> marker, if any


def split_cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def number_check(level: int, text: str, counters: list[int], appendix: bool) -> str:
    """Strip and check the section number of a heading; return the title."""
    if level == 2:
        m = re.match(r"Appendix ([A-Z]) (.+)$", text) if appendix else re.match(r"(\d+) (.+)$", text)
        if m is None:
            raise BuildError(f"heading without the expected number: {text!r}")
        counters[0] += 1
        counters[1] = 0
        expect = chr(ord("A") + counters[0] - 1) if appendix else str(counters[0])
        if m.group(1) != expect:
            raise BuildError(f"heading {text!r} is numbered {m.group(1)}, LaTeX will number it {expect}")
        return m.group(2)
    m = re.match(r"([A-Z]|\d+)\.(\d+) (.+)$", text)
    if m is None:
        raise BuildError(f"subheading without the expected number: {text!r}")
    counters[1] += 1
    top = chr(ord("A") + counters[0] - 1) if appendix else str(counters[0])
    if m.group(1) != top or int(m.group(2)) != counters[1]:
        raise BuildError(f"heading {text!r}: LaTeX will number it {top}.{counters[1]}")
    return m.group(3)


def convert_part(md: str, exe: str, known: set[int], appendix: bool) -> tuple[str, list[Float]]:
    """Convert the body or the appendices: headings, floats and code by the build, prose by pandoc."""
    lines = md.split("\n")
    pieces: list[tuple[str, str]] = []  # ("md", markdown) or ("raw", latex) or ("float", index)
    floats: list[Float] = []
    headings: list[tuple[int, str]] = []
    counters = [0, 0]
    i = 0
    buf: list[str] = []

    def flush() -> None:
        if buf:
            pieces.append(("md", "\n".join(buf)))
            buf.clear()

    def take_caption(j: int, kind: str) -> tuple[str, str, int]:
        while j < len(lines) and not lines[j].strip():
            j += 1
        m = CAPTION.match(lines[j]) if j < len(lines) else None
        if m is None or m.group(1).lower() != kind:
            raise BuildError(f"a {kind} is not followed by its *{kind.title()} n.* caption (line {j + 1})")
        return m.group(2), m.group(3), j + 1

    while i < len(lines):
        line = lines[i]
        h = HEADING.match(line)
        img = IMAGE.match(line)
        marker = TABLE_MARKER.match(line)
        if h:
            flush()
            title = number_check(len(h.group(1)), h.group(2), counters, appendix)
            headings.append((len(h.group(1)), title))
            pieces.append(("heading", str(len(headings) - 1)))
            i += 1
        elif img:
            flush()
            label, caption, i = take_caption(i + 1, "figure")
            if label != img.group(2):
                raise BuildError(f"image {img.group(1)} is followed by the caption of Figure {label}")
            floats.append(Float("figure", label, caption, image=img.group(3)))
            pieces.append(("float", str(len(floats) - 1)))
        elif marker or line.startswith("|"):
            flush()
            name = ""
            if marker:
                name = marker.group(1)
                i += 1
                while not lines[i].strip():
                    i += 1
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(split_cells(lines[i]))
                i += 1
            if len(rows) < 3 or not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
                raise BuildError(f"malformed table before line {i + 1}")
            if any(len(r) != len(rows[0]) for r in rows):
                raise BuildError(f"table before line {i + 1} has rows of different lengths")
            label, caption, i = take_caption(i, "table")
            floats.append(Float("table", label, caption, rows=[rows[0], *rows[2:]], marker=name))
            pieces.append(("float", str(len(floats) - 1)))
        elif line.startswith("```"):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            if j == len(lines):
                raise BuildError("unclosed code block")
            code = "\n".join(lines[i + 1 : j])
            if "\\end{verbatim}" in code:
                raise BuildError("code block contains \\end{verbatim}")
            verb = "\\begin{footnotesize}\n\\begin{verbatim}\n" + code + "\n\\end{verbatim}\n\\end{footnotesize}"
            if CJK.search(code):
                verb = "\\begin{CJK}{UTF8}{ipxm}\n" + verb + "\n\\end{CJK}"
            pieces.append(("raw", verb))
            i = j + 1
        else:
            buf.append(line)
            i += 1
    flush()

    # One pandoc call for all prose, with the raw pieces passed through as raw LaTeX blocks.
    fragments: list[str] = []
    for _, title in headings:
        fragments.append(replace_citations(title, known))
    for f in floats:
        fragments.append(replace_citations(f.caption, known))
        for row in f.rows:
            fragments.extend(replace_citations(c, known) if c else r"\relax{}" for c in row)
    converted = iter(pandoc_fragments(fragments, exe))
    head_tex = [next(converted) for _ in headings]
    for f in floats:
        f.caption = next(converted)
        f.rows = [[next(converted) for _ in row] for row in f.rows]

    md_parts = []
    for kind, value in pieces:
        if kind == "md":
            md_parts.append(replace_citations(value, known))
        else:
            md_parts.append(f"\n\n```{{=latex}}\n%%PIECE:{kind}:{len(md_parts)}\n```\n\n")
    tex = pandoc("\n".join(md_parts), exe)

    def piece(m: re.Match[str]) -> str:
        kind, idx = m.group(1), int(m.group(2))
        value = pieces[idx][1]
        if kind == "raw":
            return value
        if kind == "heading":
            level, _ = headings[int(value)]
            cmd = "section" if level == 2 else "subsection"
            reset = "\\setcounter{table}{0}\\setcounter{figure}{0}\n" if appendix and level == 2 else ""
            return f"{reset}\\{cmd}{{{head_tex[int(value)]}}}"
        return render_float(floats[int(value)])

    tex, n = re.subn(r"%%PIECE:(\w+):(\d+)", piece, tex)
    if n != sum(1 for k, _ in pieces if k != "md"):
        raise BuildError("a heading, float or code block was lost in conversion")
    return tidy(tex), floats


#: Characters of \footnotesize text that fit on a line of the page, upright and rotated (estimated
#: from the rendered page; the read-back and the Overfull warnings are the check).
LINE_CHARS, ROTATED_CHARS = 80, 125
#: A column no wider than this (in characters) is never wrapped, so that pair labels stay on a line.
SHORT_COLUMN = 16


def column_widths(rows: list[list[str]]) -> tuple[list[float], bool]:
    """Column widths as fractions of the line, and whether the table must be rotated.

    A column of numbers, or of short labels, is given its natural width so that it does not wrap; a
    column with longer text may wrap down to its longest word. The table is rotated only when it does
    not fit upright even with that wrapping.
    """

    def plain(cell: str) -> str:
        cell = cell.replace("\\_", "_").replace("--", "-")
        return re.sub(r"\\[a-zA-Z]+|\\[()]|[{}$\\^]", "", cell)

    def size(s: str) -> float:
        """Width in average lower-case characters; capitals and "_" are wider."""
        return sum(1.45 if ch.isupper() or ch == "_" else 1.0 for ch in s)

    cells = [[plain(c) for c in row] for row in rows]
    ncol = len(cells[0])
    body = cells[1:]
    word = [max(size(w) for row in cells for w in (row[k].split() or [""])) + 2 for k in range(ncol)]
    natural = [max(max(size(row[k]) + 2 for row in body), word[k]) for k in range(ncol)]
    numeric = re.compile(r"[\d\s.,;:\[\]()+\-−–—/=%]*")
    text = [
        natural[k] > SHORT_COLUMN and any(not numeric.fullmatch(row[k]) and len(row[k].split()) >= 2 for row in body)
        for k in range(ncol)
    ]
    need = sum(word[k] if text[k] else natural[k] for k in range(ncol))
    wide = need > LINE_CHARS
    line = ROTATED_CHARS if wide else LINE_CHARS
    widths = [n / line for n in natural]
    floor = [word[k] / line if text[k] else widths[k] for k in range(ncol)]
    excess = sum(widths) - 1.0
    if excess > 0:
        # Narrow the running-text columns first, down to their longest word.
        slack = sum(w - f for w, f in zip(widths, floor, strict=True))
        if slack > 0:
            cut = min(excess / slack, 1.0)
            widths = [w - (w - f) * cut for w, f in zip(widths, floor, strict=True)]
    return [w / sum(widths) for w in widths], wide  # fill the line exactly


def render_float(f: Float) -> str:
    lab = f"\\label{{{f.kind[:3]}:{f.label}}}"
    if f.kind == "figure":
        return (
            "\\begin{figure}[tbp]\n\\centering\n"
            f"\\includegraphics[width=\\linewidth]{{{f.image}}}\n"
            f"\\caption{{{f.caption}}}{lab}\n\\end{{figure}}"
        )
    widths, wide = column_widths(f.rows)
    env = "sidewaystable" if wide else "table"
    spec = "".join(
        f">{{\\raggedright\\arraybackslash}}p{{\\dimexpr {w:.3f}\\linewidth-2\\tabcolsep\\relax}}" for w in widths
    )
    body = [" & ".join(c if c != r"\relax{}" else "" for c in row) + r" \\" for row in f.rows]
    marker = f"% table: {f.marker}\n" if f.marker else ""
    return (
        f"{marker}\\begin{{{env}}}[tbp]\n\\caption{{{f.caption}}}{lab}\n\\footnotesize\n"
        f"\\begin{{tabular}}{{@{{}}{spec}@{{}}}}\n\\toprule\n{body[0]}\n\\midrule\n"
        + "\n".join(body[1:])
        + f"\n\\bottomrule\n\\end{{tabular}}\n\\end{{{env}}}"
    )


# --------------------------------------------------------------------------------------------
# The document


def read_author(cff: Path) -> dict[str, str]:
    text = cff.read_text(encoding="utf-8")
    out = {}
    for key in ("family-names", "given-names", "orcid", "affiliation"):
        m = re.search(rf'(?m)^\s+-?\s*{key}: "([^"]+)"$', text)
        if m is None:
            raise BuildError(f"CITATION.cff has no {key}")
        out[key] = m.group(1)
    return out


def preamble() -> str:
    decl = "\n".join(
        f"\\DeclareUnicodeCharacter{{{ord(ch):04X}}}{{{tex}}}" for ch, tex in UNICODE_MAP.items() if tex
    )
    return (
        "\\documentclass[pdflatex,sn-mathphys-num]{sn-jnl}\n\n"
        "\\usepackage{graphicx}\n\\usepackage{amsmath,amssymb,amsfonts}\n"
        "\\usepackage[title]{appendix}\n\\usepackage{textcomp}\n\\usepackage{booktabs}\n"
        "\\usepackage{array}\n\\usepackage{rotating}\n\\usepackage{CJKutf8}\n\n"
        f"{decl}\n"
        "\\providecommand{\\tightlist}{\\setlength{\\itemsep}{0pt}\\setlength{\\parskip}{0pt}}\n\n"
        "\\raggedbottom\n"
    )


def build(main_md: Path, cff: Path, email: str | None, exe: str) -> tuple[str, list[tuple[int, int]], list[Float]]:
    text = main_md.read_text(encoding="utf-8")
    doc = parse(text)
    known = {b.number for b in doc.references}
    order = cite_order(doc)
    uncited = known - set(order)
    if uncited:
        raise BuildError(f"references never cited: {sorted(uncited)}")
    author = read_author(cff)

    title, abstract, *kw = pandoc_fragments(
        [doc.title, replace_citations(doc.abstract, known), *doc.keywords], exe
    )
    body, floats = convert_part(doc.body, exe, known, appendix=False)
    app, afloats = convert_part(doc.appendices, exe, known, appendix=True)
    stm_tex = pandoc_fragments([replace_citations(t, known) for _, t in doc.statements], exe)
    stm_labels = pandoc_fragments([lab for lab, _ in doc.statements], exe)
    by_number = {b.number: b for b in doc.references}
    bib_tex = pandoc_fragments([replace_citations(by_number[n].text, known) for n in order], exe)
    bib_tex = [re.sub(r"DOI:(\S+?)\.?$", lambda m: rf"DOI:\nolinkurl{{{m.group(1)}}}.", b) for b in bib_tex]

    mail = rf"\email{{{email}}}" if email else rf"\email{{{EMAIL_PLACEHOLDER}}}"
    orcid = author["orcid"].rsplit("/", 1)[-1]
    front = (
        f"\\title{{{title}}}\n\n"
        f"\\author*[1]{{\\fnm{{{author['given-names']}}} \\sur{{{author['family-names']}}}}}{mail}\n"
        f"\\affil*[1]{{\\orgname{{{author['affiliation']}}}, ORCID \\href{{{author['orcid']}}}{{{orcid}}}}}\n\n"
        f"\\abstract{{{abstract}}}\n\n\\keywords{{{', '.join(kw)}}}\n\n\\maketitle\n"
    )
    back = "\\backmatter\n\n\\section*{Statements and Declarations}\n\n" + "\n\n".join(
        f"\\bmhead{{{lab}}}\n{t}" for lab, t in zip(stm_labels, stm_tex, strict=True)
    )
    bib = "\\begin{thebibliography}{99}\n\n" + "\n\n".join(
        f"\\bibitem{{r{n}}}\n{t}" for n, t in zip(order, bib_tex, strict=True)
    ) + "\n\n\\end{thebibliography}\n"
    tex = (
        preamble()
        + "\n\\begin{document}\n\n"
        + front
        + "\n"
        + body
        + "\n\n"
        + back
        + "\n\n\\begin{appendices}\n\n"
        + app
        + "\n\n\\end{appendices}\n\n"
        + bib
        + "\n\\end{document}\n"
    )
    check_characters(tex)
    check_math(tex)
    return tidy(tex), [(n, k + 1) for k, n in enumerate(order)], floats + afloats


def check_math(tex: str) -> None:
    """A "$" that pandoc did not read as math ("$x = $", with a space before the closing "$") is set
    as a literal dollar sign; main.md has no dollar sign as text, so any is a markup error."""
    m = re.search(r"\\\$", tex)
    if m:
        raise BuildError(f"a $ was not read as math: {tex[max(0, m.start() - 40) : m.end() + 40]!r}")


def check_characters(tex: str) -> None:
    outside = re.sub(r"\\begin\{CJK\}.*?\\end\{CJK\}", "", tex, flags=re.DOTALL)
    bad = sorted({ch for ch in outside if ord(ch) > 127 and ch not in UNICODE_MAP})
    if bad:
        raise BuildError("characters pdfLaTeX is not set up for: " + " ".join(f"U+{ord(c):04X}" for c in bad))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=REPO / "build" / "submission")
    ap.add_argument("--main", type=Path, default=REPO / "manuscript" / "main.md")
    ap.add_argument("--email", default=None, help="corresponding e-mail; given only when building the upload")
    args = ap.parse_args(argv)
    try:
        tex, mapping, _ = build(args.main, REPO / "CITATION.cff", args.email, pandoc_path())
    except BuildError as exc:
        print(f"make_latex: {exc}", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "main.tex").write_bytes(tex.encode("utf-8"))
    (args.out / "citation-map.tsv").write_bytes(
        ("permanent\tsubmission\n" + "".join(f"{a}\t{b}\n" for a, b in mapping)).encode("utf-8")
    )
    shutil.copyfile(REPO / "submission" / "template" / "sn-jnl.cls", args.out / "sn-jnl.cls")
    for fig in sorted((REPO / "manuscript" / "figures").glob("fig*.pdf")):
        shutil.copyfile(fig, args.out / fig.name)
    if not args.email:
        print("make_latex: WARNING no --email; the page carries a placeholder (not for upload)", file=sys.stderr)
    print(f"make_latex: wrote {args.out / 'main.tex'} ({len(mapping)} references)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
