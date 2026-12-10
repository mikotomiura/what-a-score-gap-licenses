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


# --------------------------------------------------------------------------- tables
def test_table_cell_altered_in_text(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"| qwen3:14b | 0.723 [", b"| qwen3:14b | 0.724 [")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[TABLE] e2_models row 4" in out
    assert "'0.724" in out


def test_table_primary_changed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "raw" / "exp2-verdict.json", b'"C_al": 0.7227328431372549', b'"C_al": 0.7237328431372549')
    code, out = run(tree, capsys)
    assert code == 1
    assert "[TABLE] e2_models row 4" in out


def test_table_marker_removed(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"<!-- table: e1_named -->", b"")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[TABLE] e1_named: no Markdown table follows" in out
    # the unchecked body is then scanned for numerals like any other text
    assert "[UNSOURCED]" in out


def test_table_row_dropped(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    row = "| O_time | 14b − gemma | 0.170 | 0.117 | +0.005 | +0.164 | no | none | 0.008 |\n".encode()
    replace_once(tree / "main.md", row, b"")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[TABLE] e1_named: primary gives 28 rows, manuscript has 27" in out


def test_number_in_table_header_is_not_exempt(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"| Task | Pair $a - b$ |", b"| Task (0.123) | Pair $a - b$ |")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[UNSOURCED]" in out and "'0.123'" in out


def test_marker_without_ledger_entry(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"<!-- table: e1_models -->", b"<!-- table: e1_modelz -->")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[TABLE] e1_modelz: marker in the manuscript has no [t.e1_modelz]" in out
    assert "[TABLE] e1_models: no Markdown table follows" in out


# --------------------------------------------------------------------------- phrases of counts
def test_count_in_a_phrase_follows_the_primary(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # the first sensitivity flag in the file is O_time's qwen3:14b - qwen3:1.7b; set it to true
    replace_once(tree / "raw" / "exp1-verdict.json", b'"sensitivity_ok": false', b'"sensitivity_ok": true')
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISMATCH] e1_sens_otime_pair" in out
    assert "[TABLE] e1_named row 24" in out


def test_word_for_a_count_altered_in_text(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    replace_once(tree / "main.md", b"holds for six of the 11 named pairs", b"holds for seven of the 11 named pairs")
    code, out = run(tree, capsys)
    assert code == 1
    assert "[UNUSED] e2_sens" in out


def test_unsourced_number_in_related_work(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # §2 is prose like the rest: a number quoted there without a ledger or allow entry fails
    replace_once(
        tree / "main.md",
        b"review the construct validity of LLM benchmarks in 445 articles",
        b"review the construct validity of LLM benchmarks in 446 articles",
    )
    code, out = run(tree, capsys)
    assert code == 1
    assert "'446'" in out


def test_reference_list_is_not_scanned(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # bibliographic numbers in the reference list are checked by check_refs.py, not here
    replace_once(tree / "main.md", b"58(301), 13\xe2\x80\x9330, 1963", b"58(302), 13\xe2\x80\x9331, 1964")
    code, out = run(tree, capsys)
    assert code == 0, out


@pytest.mark.parametrize(
    ("old", "new", "key"),
    [
        # each of these counts also occurs elsewhere, and the new value is itself a ledger text;
        # only the phrase of this place catches the change
        (
            b"differences of 11 named pairs by more than $",
            b"differences of 12 named pairs by more than $",
            "abstract_e2_named",
        ),
        (b"changed 11 model", b"changed 12 model", "abs_e2"),
        (b"three of four tasks gave 28 named pairs", b"three of four tasks gave 12 named pairs", "abs_ladder"),
        (b"; 10 of these and eight", b"; 12 of these and eight", "abs_ladder"),
        (b"and eight of the 12 meet the", b"and seven of the 12 meet the", "abs_ladder"),
        (b"The other 16 pass the policy check, five by", b"The other 16 pass the policy check, four by", "abs_ladder"),
        (b"the condition also holds for eight v3 pairs", b"the condition also holds for seven v3 pairs", "intro_v3_worst"),
        (
            b"In Experiment 1, 28 pairs were named (",
            b"In Experiment 1, 12 pairs were named (",
            "intro_ladder",
        ),
        (b"of the 16 pairs that thus pass step 2", b"of the 12 pairs that thus pass step 2", "intro_ladder2"),
        (b"the 16 named pairs of these two tasks pass step 2", b"the 12 named pairs of these two tasks pass step 2", "e1_step2"),
        (b"The count of 16 is inherited", b"The count of 12 is inherited", "e1_step2"),
        (b"condition holds for 18 pairs", b"condition holds for 12 pairs", "e1_step3"),
        (b"so for 10 pairs the direction", b"so for 12 pairs the direction", "e1_step3_ladder"),
        (b"in exactly the 11 named pairs", b"in exactly the 12 named pairs", "e2_enlarge"),
        (b"exceeds it in absolute value in 12,", b"exceeds it in absolute value in 11,", "e2_enlarge"),
        (b"changes the differences of 11 of the 15 model pairs", b"changes the differences of 11 of the 30 model pairs", "e2_share_of_pairs"),
        (b"they do for 10 of the 11 pairs", b"they do for 11 of the 11 pairs", "e2_anti_r_dominant"),
        (b"of $q$ (+0.006) outweighs", b"of $q$ (+0.007) outweighs", "e2_anti_q_exception"),
        (b"for one of the five O_time pairs", b"for two of the five O_time pairs", "e1_rep_counts_o"),
        (b"All 29 O_time policies", b"All 12 O_time policies", "covered_counts"),
    ],
)
def test_count_repeated_in_abstract_and_introduction(
    tree: Path, capsys: pytest.CaptureFixture[str], old: bytes, new: bytes, key: str
) -> None:
    replace_once(tree / "main.md", old, new)
    code, out = run(tree, capsys)
    assert code == 1
    assert f"[UNUSED] {key}" in out


def test_report_survives_a_console_without_the_characters(tree: Path) -> None:
    # under cp932 the en dash of a report cannot be encoded; the checker must still report the
    # problem and exit 1 (a traceback would also exit 1 and look like a detection)
    import os
    import subprocess
    import sys

    replace_once(tree / "main.md", b"## 4 Experiment 1", b"Range 0.123\xe2\x80\x930.456.\n\n## 4 Experiment 1")
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO / "analysis" / "scripts" / "check_numbers.py"),
            "--manuscript",
            str(tree / "main.md"),
            "--data-root",
            str(tree / "raw"),
        ],
        capture_output=True,
        env={**os.environ, "PYTHONIOENCODING": "cp932"},
        check=False,
    )
    out = proc.stdout.decode("cp932")
    assert proc.returncode == 1, proc.stderr.decode("cp932", "replace")
    assert b"Traceback" not in proc.stderr
    assert "[UNSOURCED]" in out and "'0.123'" in out
    assert "2 problem(s)" in out


def test_ladder_count_follows_the_posthoc_primary(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # the steps of the ladder are read from the post hoc recomputation; a change there must reach
    # every place that quotes the count of step 3
    replace_once(tree / "raw" / "posthoc.json", b'"worst_case": 10', b'"worst_case": 11')
    code, out = run(tree, capsys)
    assert code == 1
    for key in (
        "abs_ladder",
        "intro_ladder2",
        "e1_step3_ladder",
        "fig2_caption",
    ):
        assert f"[MISMATCH] {key}:" in out


def test_policy_scores_follow_the_registered_check(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # step 2 is decided per task by the range of the registered policy scores; a nonzero v2 policy and a
    # changed v3 extreme must both reach the text
    raw = tree / "raw" / "exp1-policies.json"
    replace_once(raw, b'"label_prior[asc]": {\n          "C": 0.0', b'"label_prior[asc]": {\n          "C": 0.2')
    replace_once(raw, b'"C": 0.0640625', b'"C": 0.0740625')
    code, out = run(tree, capsys)
    assert code == 1
    for key in ("e1_no_policy_v2_otime", "app_a_v2_zero", "v3_policy_range", "app_a_v3_range"):
        assert f"[MISMATCH] {key}:" in out


def test_policy_P_range_and_mutation_counts_follow_their_primaries(
    tree: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    replace_once(tree / "raw" / "exp2-policies.json", b'"digit_plus_position": 1.0', b'"digit_plus_position": 0.9')
    replace_once(tree / "raw" / "exp2-policies.json", b'"match_last": 1.0', b'"match_last": 0.9')
    replace_once(tree / "raw" / "exp2-policies.json", b'"minority_tag_tail5": 1.0', b'"minority_tag_tail5": 0.9')
    replace_once(tree / "raw" / "exp2-policies.json", b'"same_tag_as_last_row": 1.0', b'"same_tag_as_last_row": 0.9')
    replace_once(tree / "raw" / "exp2-policies.json", b'"tag_length[last]": 1.0', b'"tag_length[last]": 0.9')
    replace_once(tree / "raw" / "exp1-mutation.json", b'"status": "KILLED"', b'"status": "SURVIVED"')
    code, out = run(tree, capsys)
    assert code == 1
    for key in ("e2_policy_range", "mutation_e1"):
        assert f"[MISMATCH] {key}:" in out


def test_covered_policies_must_score_zero(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Table A1 and section 4.3 say that the theorem of Appendix B covers every registered O_time policy; a covered
    # policy with a nonzero score in the registered check must reach both the count and the "Covered" column
    raw = tree / "raw" / "exp1-policies.json"
    replace_once(
        raw,
        b'"bigger_digit_if_later[first]": {\n          "C": 0.0',
        b'"bigger_digit_if_later[first]": {\n          "C": 0.05',
    )
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISMATCH] covered_counts:" in out
    assert "[TABLE] policy_families row" in out


def test_enlargement_follows_the_model_scores(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # section 5.2 says the aligned difference has the sign of the T difference and exceeds it in absolute value in
    # exactly the named pairs (12 of the 15 exceed it in absolute value alone);
    # moving one model's aligned score so that an unnamed pair also grows must break the sentence
    # (llama3.1:8b 0.041 -> 0.200 makes llama3.1:8b - qwen3:1.7b, which is not named, grow beyond its T difference)
    replace_once(tree / "raw" / "exp2-verdict.json", b'"C_al": 0.04064542483660131', b'"C_al": 0.2')
    code, out = run(tree, capsys)
    assert code == 1
    assert "[MISMATCH] e2_enlarge:" in out
