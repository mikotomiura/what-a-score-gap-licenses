#!/usr/bin/env bash
# Build the submission source and PDF from manuscript/main.md, then read the PDF back.
#   bash submission/build.sh                       (placeholder e-mail; for checking)
#   bash submission/build.sh --email you@host      (the file that is uploaded; the address is not stored)
# Needs uv, pdflatex (with CJKutf8 and the IPAex Type 1 fonts) and pdftotext.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=build/submission
rm -rf "$OUT"
uv run --no-project --with pypandoc-binary==1.17 python analysis/scripts/make_latex.py --out "$OUT" "$@"
(
  cd "$OUT"
  for _ in 1 2 3; do
    pdflatex -interaction=nonstopmode -halt-on-error main.tex > build.log 2>&1 || { tail -40 main.log; exit 1; }
  done
  pdftotext -enc UTF-8 main.pdf main.txt
)
python analysis/scripts/check_pdf_text.py "$OUT"
python - "$OUT" <<'EOF'
import sys, zipfile
from pathlib import Path
out = Path(sys.argv[1])
with zipfile.ZipFile(out / "submission-source.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for name in ("main.tex", "sn-jnl.cls", "fig1.pdf", "fig2.pdf", "fig3.pdf"):
        info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, (out / name).read_bytes())
EOF
echo "build.sh: $OUT/main.pdf and $OUT/submission-source.zip"
