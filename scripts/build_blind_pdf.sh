#!/usr/bin/env bash
# Build an anonymous manuscript PDF. Fails if an author identifier remains.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
SRC="docs/PAPER_DRAFT_0.md"
BUILD_DIR="build/blind"
mkdir -p "$BUILD_DIR"
python3 - << 'PY'
from pathlib import Path
from src.blind_submission import assert_blind, strip_identifiers
src = Path("docs/PAPER_DRAFT_0.md").read_text(encoding="utf-8")
out = Path("build/blind/PAPER_DRAFT_0_blind.md")
out.write_text(strip_identifiers(src), encoding="utf-8")
assert_blind(out)
print(out)
PY

if command -v pandoc >/dev/null 2>&1; then
  if pandoc "$BUILD_DIR/PAPER_DRAFT_0_blind.md" -o "$BUILD_DIR/PAPER_DRAFT_0_blind.pdf"; then
    echo "Wrote $BUILD_DIR/PAPER_DRAFT_0_blind.pdf"
  else
    echo "pandoc is installed but PDF conversion failed. Blind markdown is ready at $BUILD_DIR/PAPER_DRAFT_0_blind.md" >&2
    exit 1
  fi
elif command -v weasyprint >/dev/null 2>&1 || command -v wkhtmltopdf >/dev/null 2>&1; then
  echo "pandoc is missing. Install pandoc to emit the PDF. Blind markdown passed the anonymity check." >&2
  exit 1
else
  echo "No PDF engine found (pandoc, weasyprint, or wkhtmltopdf). Blind markdown passed the anonymity check." >&2
  exit 1
fi
