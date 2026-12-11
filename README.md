# What a score gap licenses

*Paired controls for comparing small open models on context-record tasks*

This repository holds the manuscript (`manuscript/main.md`, the version submitted to the journal) and the records its numbers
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
uv run --no-project --with pytest --with pypandoc-binary==1.17 python -m pytest -q analysis/tests
```

## Building the submission

The journal version (LaTeX, Springer Nature template) is built from `manuscript/main.md`; there is
no second copy of the text. `analysis/scripts/make_latex.py` converts it with pandoc 3.9 into
`build/submission/main.tex`, renumbering the references in order of first citation; pdfLaTeX sets
it; `analysis/scripts/check_pdf_text.py` reads the PDF back and checks every word, ledger number,
table and float number against `main.md`. One command (needs uv, a TeX distribution with `CJKutf8`
and the IPAex Type 1 fonts, and `pdftotext`):

```
bash submission/build.sh
```

The template class is vendored unmodified in `submission/template/` (LPPL; source and SHA-256 in
`VENDORED.json`). The page carries a placeholder where the corresponding author's e-mail address goes;
the address is given only when the uploaded file is built (`--email`) and is not stored here.

## Layout

- `manuscript/` — the manuscript and the number ledger.
- `data/raw/` — byte-identical copies of the decision records, the records of the sensitivity
  analyses and post hoc recomputations, the pre-registration simulations and each run's metadata;
  provenance and SHA-256 in `data/data.md`. The decision records hold the pre-registered decisions
  and secondary descriptions; the manuscript marks every quantity as pre-registered or post hoc
  where it is used (some quantities in `sensitivity.json`, such as the replicate-mean bounds of v2
  and v3, recompute pre-registered secondary descriptions that are also in the decision record).
  The per-call records (each output with the SHA-256 of the messages sent) are deposited in Zenodo with a
  fixed version of this repository: https://doi.org/10.5281/zenodo.25095748.
- `analysis/` — the number check, the submission build and read-back check, their tests, and `analysis/figures/make_figures.py`, which draws the
  figures in `manuscript/figures/` from `data/raw/`
  (`uv run --no-project --with matplotlib python analysis/figures/make_figures.py`).

## Licence

- Code (`analysis/`): Apache-2.0 OR MIT (`LICENSE`, `LICENSE-MIT`).
- Manuscript (`manuscript/`) and data (`data/`): CC-BY-4.0 (`LICENSE-CC-BY-4.0.txt`).
  The run metadata in `data/raw/meta/` includes the chat templates of the models, which are not
  covered by CC-BY-4.0: each is redistributed under the terms of its model (Gemma Terms of Use,
  Llama 3.1 Community License, Apache-2.0), copied with the required notices in `data/third-party/`.
  Built with Llama.
