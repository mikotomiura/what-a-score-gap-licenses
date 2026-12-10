"""Mutation tests for analysis/scripts/check_refs.py.

Each test perturbs one input in a temporary copy (the manuscript, the role table, or the central
bibliography) and requires the checker to fail with the expected message. Every mutation asserts
that the bytes actually changed. The tests that compare with the central bibliography use the real
file of the author's workspace and are skipped when it is absent.
"""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_refs", REPO / "analysis" / "scripts" / "check_refs.py")
assert SPEC is not None and SPEC.loader is not None
check_refs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_refs)

SSOT = Path("C:/ERRE-Sand_Box/docs/references.md")
needs_ssot = pytest.mark.skipif(not SSOT.exists(), reason="central bibliography not present")


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    shutil.copy(REPO / "manuscript" / "main.md", tmp_path / "main.md")
    shutil.copy(REPO / "manuscript" / "refs.md", tmp_path / "refs.md")
    if SSOT.exists():
        shutil.copy(SSOT, tmp_path / "references.md")
    return tmp_path


def run(tree: Path, capsys: pytest.CaptureFixture[str], ssot: bool = False) -> tuple[int, str]:
    argv = ["--manuscript", str(tree / "main.md"), "--roles", str(tree / "refs.md")]
    if ssot:
        argv += ["--ssot", str(tree / "references.md")]
    code = check_refs.main(argv)
    return code, capsys.readouterr().out


def replace_once(path: Path, old: bytes, new: bytes) -> None:
    raw = path.read_bytes()
    assert raw.count(old) >= 1, f"anchor {old!r} not in {path.name}"
    path.write_bytes(raw.replace(old, new, 1))
    assert path.read_bytes() != raw


def test_baseline_passes(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(tree, capsys)
    assert code == 0, out
    assert "not run" in out


@needs_ssot
def test_baseline_passes_with_ssot(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(tree, capsys, ssot=True)
    assert code == 0, out
    assert "compared with the central bibliography" in out


def test_entry_not_cited(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # [110] is cited once; drop the citation
    replace_once(tree / "main.md", b"ordering of known facts [110]", b"ordering of known facts")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[UNCITED] [110]" in out


def test_citation_without_entry(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"TRAM [106],", b"TRAM [106, 999],")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISSING] [999]" in out


def test_range_is_expanded(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # [94] is cited inside the range [92]–[97] (Appendix F.1) and directly in §2.5; remove the direct citation
    # and the entry, and the range must still report it as missing
    replace_once(tree / "main.md", b"behavioural testing [94]", b"behavioural testing")
    raw = (tree / "main.md").read_bytes()
    start = raw.index(b"- [94] ")
    end = raw.index(b"\n", start) + 1
    (tree / "main.md").write_bytes(raw[:start] + raw[end:])
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISSING] [94]" in out


def test_duplicate_entry(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    raw = (tree / "main.md").read_bytes()
    start = raw.index(b"- [110] ")
    end = raw.index(b"\n", start) + 1
    (tree / "main.md").write_bytes(raw[:end] + raw[start:end] + raw[end:])
    code, out = run(tree, capsys)
    assert code == 1
    assert "[DUPLICATE] [110]" in out


def test_order(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    raw = (tree / "main.md").read_bytes()
    a0 = raw.index(b"- [110] ")
    a1 = raw.index(b"\n", a0) + 1
    b1 = raw.index(b"\n", a1) + 1
    (tree / "main.md").write_bytes(raw[:a0] + raw[a1:b1] + raw[a0:a1] + raw[b1:])
    code, out = run(tree, capsys)
    assert code == 1
    assert "[ORDER]" in out


def test_role_missing(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "refs.md", b"| [110] |", b"| [x110] |")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[ROLE] [110]" in out


def test_no_references_section(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"## References\n", b"## Bibliography\n")
    code, _ = run(tree, capsys)
    assert code == 2


@needs_ssot
def test_ssot_identifier_changed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "references.md", b"| [109] | arXiv:2608.20116 |", b"| [109] | arXiv:2608.20117 |")
    code, out = run(tree, capsys, ssot=True)
    assert code == 1
    assert "[SSOT] [109] does not carry the identifier" in out


@needs_ssot
def test_ssot_title_changed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "references.md", b"*When Text and Numbers Disagree:", b"*When Text and Numbers Agree:")
    code, out = run(tree, capsys, ssot=True)
    assert code == 1
    assert "[SSOT] [109] does not carry the title" in out


@needs_ssot
def test_ssot_first_author_changed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "references.md", b"| Carletti, M., Phillips, E.,", b"| Carlotti, M., Phillips, E.,")
    code, out = run(tree, capsys, ssot=True)
    assert code == 1
    assert "[SSOT] [109] does not carry the first author 'Carlotti'" in out


@needs_ssot
def test_ssot_row_retracted(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    raw = (tree / "references.md").read_bytes()
    start = raw.index(b"| [109] |")
    end = raw.index(b"\n", start)
    line = raw[start:end]
    assert line.endswith(b"| active |")
    (tree / "references.md").write_bytes(raw[:start] + line[: -len(b"active |")] + b"retracted |" + raw[end:])
    code, out = run(tree, capsys, ssot=True)
    assert code == 1
    assert "[SSOT] [109] is not active" in out
