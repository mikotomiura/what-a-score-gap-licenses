"""Mutation tests for analysis/scripts/check_numbers.py.

Each test perturbs one input in a temporary copy (a primary record, the manuscript, or a run's
metadata) and requires the checker to fail with the expected message. The baseline test requires
it to pass on the files as shipped. Every mutation asserts that the bytes actually changed, so a
mutation whose anchor is missing cannot pass as a survived mutant.
"""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_numbers", REPO / "analysis" / "scripts" / "check_numbers.py")
assert SPEC is not None and SPEC.loader is not None
check_numbers = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_numbers)

LEDGER = REPO / "manuscript" / "numbers.toml"
MANUSCRIPT = REPO / "manuscript" / "main.md"
DATA = REPO / "data" / "raw"


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    shutil.copytree(DATA, tmp_path / "raw")
    shutil.copy(MANUSCRIPT, tmp_path / "main.md")
    return tmp_path


def run(tree: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = check_numbers.main(
        ["--ledger", str(LEDGER), "--manuscript", str(tree / "main.md"), "--data-root", str(tree / "raw")]
    )
    return code, capsys.readouterr().out


def replace_once(path: Path, old: bytes, new: bytes) -> None:
    raw = path.read_bytes()
    assert raw.count(old) >= 1, f"anchor {old!r} not in {path.name}"
    path.write_bytes(raw.replace(old, new, 1))
    assert path.read_bytes() != raw


def test_baseline_passes(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(tree, capsys)
    assert code == 0, out


def test_primary_value_changed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "raw" / "parser_check" / "shapes.json", b'"exact": 260465', b'"exact": 260466')
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISMATCH] parser_total" in out


def test_one_run_decoded_differently(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    meta = max((tree / "raw" / "meta").rglob("meta.json"))
    replace_once(meta, b'"temperature": 0.7', b'"temperature": 0.6')
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISMATCH] temperature" in out


def test_unsourced_number_in_text(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"## 4 Experiment 1", b"The gap was 0.123.\n\n## 4 Experiment 1")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[UNSOURCED]" in out and "'0.123'" in out


def test_quoted_number_altered_in_text(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"260,928", b"260,929")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[UNUSED] parser_total" in out
    assert "'260,929'" in out


def test_ledger_text_does_not_mask_a_longer_number(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # "0.10" is a ledger text; "0.105" must still be reported
    replace_once(tree / "main.md", b"## 4 Experiment 1", b"A margin of 0.105.\n\n## 4 Experiment 1")
    code, out = run(tree, capsys)
    assert code == 1
    assert "'0.105'" in out


def test_missing_primary_is_reported_not_passed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tree / "raw" / "exp2-sketch.json").unlink()
    code, out = run(tree, capsys)
    assert code == 1
    assert "[ERROR] sketch_cells" in out
