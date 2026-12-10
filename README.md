# What a score gap licenses

*Paired controls for comparing small open models on context-record tasks* (draft)

This repository holds the manuscript (`manuscript/main.md`, in progress) and the records its numbers
come from. Two pre-registered experiments compare six open models of up to 14B parameters on
synthetic tasks that place a table of records in the context and ask for one option. Each task is
built from pairs of arms that swap the attribute that decides the answer (for three of the four tasks
nothing else changes), so that a stated set of policies that do not read the attribute scores zero. The manuscript reports which model-pair
score differences meet the pre-registered decision rule, what those differences do and do not
license, and what to report beside a comparison when position and recency are confounded.

## Checking the numbers

Every number in `manuscript/main.md` is listed in `manuscript/numbers.toml` with the expression
that computes it from a file in `data/raw/`; each table is listed with an expression that computes
all of its body cells, and the table that follows `<!-- table: <name> -->` in the manuscript must
equal them cell by cell. The check uses only the Python standard library (Python 3.11 or later):

```
python analysis/scripts/check_numbers.py
```

It fails when a ledger value no longer follows from its record, when a ledger text is missing from
the manuscript, when a table differs from its record, or when the manuscript contains a numeral
that is not in the ledger. The mutation
tests in `analysis/tests/` show that each of these failures is detected:

```
uv run --no-project --with pytest python -m pytest -q analysis/tests
```

## Layout

- `manuscript/` — the manuscript and the number ledger.
- `data/raw/` — byte-identical copies of the decision records, the records of the sensitivity
  analyses and post hoc recomputations, the pre-registration simulations and each run's metadata;
  provenance and SHA-256 in `data/data.md`. The decision records hold the pre-registered decisions
  and secondary descriptions; the manuscript marks every quantity as pre-registered or post hoc
  where it is used (some quantities in `sensitivity.json`, such as the replicate-mean bounds of v2
  and v3, recompute pre-registered secondary descriptions that are also in the decision record).
  The per-call records (each output with the SHA-256 of the messages sent) will be deposited in Zenodo at submission.
- `analysis/` — the number check and its tests, and `analysis/figures/make_figures.py`, which draws the
  figures in `manuscript/figures/` from `data/raw/`
  (`uv run --no-project --with matplotlib python analysis/figures/make_figures.py`).

## Licence

- Code (`analysis/`): Apache-2.0 OR MIT (`LICENSE`, `LICENSE-MIT`).
- Manuscript (`manuscript/`) and data (`data/`): CC-BY-4.0 (`LICENSE-CC-BY-4.0.txt`).
  The run metadata in `data/raw/meta/` includes the chat templates of third-party models; the terms
  for redistributing them are being checked before this repository is made public.
