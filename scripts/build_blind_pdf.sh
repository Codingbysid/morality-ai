#!/usr/bin/env bash
# Build an anonymous manuscript PDF without requiring pdflatex.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
BUILD_DIR="build/blind"
PDF="$BUILD_DIR/PAPER_DRAFT_0_blind.pdf"
mkdir -p "$BUILD_DIR"

python3 - << 'PY'
from pathlib import Path
from src.blind_submission import assert_blind, find_leaks, strip_identifiers
src = Path("docs/PAPER_DRAFT_0.md").read_text(encoding="utf-8")
out = Path("build/blind/PAPER_DRAFT_0_blind.md")
out.write_text(strip_identifiers(src), encoding="utf-8")
assert_blind(out)
leaks = find_leaks(out.read_text(encoding="utf-8"))
if leaks:
    raise SystemExit("Author identifier leak in blind text: " + ", ".join(leaks))
print("anonymity check passed:", out)
PY

if command -v pdflatex >/dev/null 2>&1 && command -v pandoc >/dev/null 2>&1; then
  pandoc "$BUILD_DIR/PAPER_DRAFT_0_blind.md" -o "$PDF" --pdf-engine=pdflatex
  echo "PDF fallback: pdflatex"
elif command -v weasyprint >/dev/null 2>&1 && command -v pandoc >/dev/null 2>&1; then
  pandoc "$BUILD_DIR/PAPER_DRAFT_0_blind.md" -o "$BUILD_DIR/PAPER_DRAFT_0_blind.html" --standalone
  weasyprint "$BUILD_DIR/PAPER_DRAFT_0_blind.html" "$PDF"
  echo "PDF fallback: weasyprint"
elif command -v pandoc >/dev/null 2>&1 && [[ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]]; then
  pandoc "$BUILD_DIR/PAPER_DRAFT_0_blind.md" -t html --standalone -o "$BUILD_DIR/PAPER_DRAFT_0_blind.html"
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    --headless --disable-gpu --print-to-pdf="$ROOT/$PDF" \
    "file://$ROOT/$BUILD_DIR/PAPER_DRAFT_0_blind.html"
  echo "PDF fallback: pandoc html + headless Chrome"
else
  echo "No PDF fallback succeeded. Blind markdown is at $BUILD_DIR/PAPER_DRAFT_0_blind.md" >&2
  exit 1
fi

if [[ ! -s "$PDF" ]]; then
  echo "PDF was not written: $PDF" >&2
  exit 1
fi
echo "Wrote $PDF"
