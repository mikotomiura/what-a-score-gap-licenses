"""Check the citations and the reference list of the manuscript.

Reference numbers are permanent identifiers from the author's central bibliography. This script

1. collects every citation ``[n]``, ``[n, m]`` and ``[n]–[m]`` in the manuscript outside the
   References section (math and code spans are skipped);
2. requires the set of cited numbers to equal the set of entries ``- [n] ...`` in the
   References section, with no duplicate entry and the entries in ascending order;
3. requires every entry to have a row in ``manuscript/refs.md`` (what the reference does);
4. with ``--ssot <path to the central references.md>``, requires each entry to carry the
   identifier (DOI, arXiv ID or URL) of the row with the same number, the title of that row
   verbatim, and the surname of its first author, and the row to be active.

Exit status: 0 when all checks that were run hold, 1 otherwise, 2 when a check could not be run.
Without ``--ssot`` the comparison with the central bibliography is reported as not run.
Only the standard library is used.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

CITE = re.compile(r"\[(\d+(?:, \d+)*)\](?:–\[(\d+)\])?")
ENTRY = re.compile(r"(?m)^- \[(\d+)\] (.+)$")
ROLE = re.compile(r"(?m)^\| \[(\d+)\] \|")
SSOT_ROW = re.compile(r"(?m)^\| \[(\d+)\] \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \| ([^|]*) \|")


def split(text: str) -> tuple[str, str]:
    m = re.search(r"(?m)^## References\s*$", text)
    if not m:
        raise ValueError("the manuscript has no '## References' section")
    return text[: m.start()], text[m.end() :]


def citations(body: str) -> set[int]:
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.DOTALL)
    body = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$\n]+\$|`[^`]*`", " ", body)
    cited: set[int] = set()
    for m in CITE.finditer(body):
        nums = [int(x) for x in m.group(1).split(", ")]
        if m.group(2):
            if len(nums) != 1 or int(m.group(2)) <= nums[0]:
                raise ValueError(f"malformed citation range {m.group(0)!r}")
            nums = list(range(nums[0], int(m.group(2)) + 1))
        cited.update(nums)
    return cited


def check_ssot(entries: dict[int, str], ssot_text: str) -> list[str]:
    rows = {int(m.group(1)): m for m in SSOT_ROW.finditer(ssot_text)}
    problems = []
    for n, line in entries.items():
        row = rows.get(n)
        if row is None:
            problems.append(f"[SSOT] [{n}] has no row in the central bibliography")
            continue
        key = row.group(2).strip()
        ident = key[len("URL:") :] if key.startswith("URL:") else key
        authors, _, title = row.group(3).partition(" — ")
        title_m = re.match(r"\*(.+?)\*", title.strip())
        surname = authors.split(",")[0].split(" (")[0].strip()
        if row.group(6).strip() != "active":
            problems.append(f"[SSOT] [{n}] is not active in the central bibliography ({row.group(6).strip()})")
        if ident not in line:
            problems.append(f"[SSOT] [{n}] does not carry the identifier {ident!r}")
        if title_m is None or f"*{title_m.group(1)}*" not in line:
            problems.append(f"[SSOT] [{n}] does not carry the title of the central row")
        if surname not in line:
            problems.append(f"[SSOT] [{n}] does not carry the first author {surname!r}")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--manuscript", type=Path, default=REPO / "manuscript" / "main.md")
    ap.add_argument("--roles", type=Path, default=REPO / "manuscript" / "refs.md")
    ap.add_argument("--ssot", type=Path, default=None)
    args = ap.parse_args(argv)

    try:
        body, refs = split(args.manuscript.read_text(encoding="utf-8"))
        roles = args.roles.read_text(encoding="utf-8")
        ssot_text = args.ssot.read_text(encoding="utf-8") if args.ssot else None
        cited = citations(body)
    except (OSError, ValueError) as exc:
        print(f"[NOT RUN] {exc}", file=sys.stderr)
        return 2

    found = [(int(m.group(1)), m.group(2)) for m in ENTRY.finditer(refs)]
    if not found:
        print("[NOT RUN] the References section has no entries", file=sys.stderr)
        return 2
    problems = []
    numbers = [n for n, _ in found]
    for n in sorted({n for n in numbers if numbers.count(n) > 1}):
        problems.append(f"[DUPLICATE] [{n}] has more than one entry")
    if numbers != sorted(numbers):
        problems.append("[ORDER] the entries are not in ascending order")
    entries = dict(found)
    for n in sorted(cited - entries.keys()):
        problems.append(f"[MISSING] [{n}] is cited but has no entry")
    for n in sorted(entries.keys() - cited):
        problems.append(f"[UNCITED] [{n}] has an entry but is not cited")
    role_ids = {int(m.group(1)) for m in ROLE.finditer(roles)}
    for n in sorted(entries.keys() - role_ids):
        problems.append(f"[ROLE] [{n}] has no row in {args.roles.name}")
    if ssot_text is not None:
        problems += check_ssot(entries, ssot_text)
        ssot_state = "compared with the central bibliography"
    else:
        ssot_state = "comparison with the central bibliography: not run (give --ssot)"

    for p in problems:
        print(p)
    print(f"checked {len(cited)} cited numbers and {len(entries)} entries; {ssot_state}; {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    # A report can contain characters the console encoding lacks (an en dash under cp932).
    # Without this the print raises, and the traceback exits 1 as if a problem had been found.
    sys.stdout.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]
    sys.exit(main())
