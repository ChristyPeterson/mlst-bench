#!/usr/bin/env bash
set -euo pipefail

#---------------
#This script wraps the make_profiles.py script and gives it a set of increasing rows with a fixed col size
#useage: bash ./generate_bench-dataset.sh
#---------------

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="${SCRIPT_DIR}/../00_data"
MAKE_PROFILES="${SCRIPT_DIR}/make_profiles.py"

mkdir -p "$DATA_DIR"

COLS=5000
ROWS=(100 500 1000 5000 10000 25000 50000 100000)

for r in "${ROWS[@]}"; do
  outfile="${DATA_DIR}/profiles_${r}x${COLS}.tsv"
  if [[ -f "$outfile" ]]; then
    echo "Skipping $outfile (already exists)"
    continue
  fi
  echo "Generating ${r} rows x ${COLS} cols -> $outfile"
  python3 "$MAKE_PROFILES" "$r" "$COLS" "$outfile"
done

echo "Done. Files in $DATA_DIR."
