#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p evidence/extra
LOG=evidence/extra/run_log.txt
: > "$LOG"
for s in 00_download 01_split 02_detect 03_embed 04_dev_select_method 05_select_pool 06_verify 07_figures 08_build_submission 09_validate; do
  echo "===== $s =====" | tee -a "$LOG"
  python "src/$s.py" 2>&1 | tee -a "$LOG"
done
python -m pip freeze > requirements.txt
echo "DONE" | tee -a "$LOG"
