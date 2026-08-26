#!/usr/bin/env bash

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PAPER="$ROOT/paper"
DIST="$ROOT/dist"
OUT="$DIST/folded_receipt_envelopes_overleaf.zip"

mkdir -p "$DIST"

if [ ! -d "$PAPER" ]; then
    printf '%s\n' "ERROR: paper directory not found: $PAPER"
    exit 1
fi

rm -f "$OUT"

(
    cd "$PAPER" || exit 1
    zip -r "$OUT" . \
      -x '*.aux' \
         '*.bbl' \
         '*.blg' \
         '*.fdb_latexmk' \
         '*.fls' \
         '*.log' \
         '*.out' \
         '*.synctex.gz' \
         '*.toc'
)

ZIP_RC=$?

printf '%s\n' \
  '== PAPER 13 OVERLEAF ZIP ==' \
  "ZIP_RC: $ZIP_RC" \
  "OUTPUT: $OUT"

if [ -f "$OUT" ]; then
    ls -lh "$OUT"
    printf '%s\n' '-- CONTENTS --'
    unzip -l "$OUT"
fi

exit "$ZIP_RC"
