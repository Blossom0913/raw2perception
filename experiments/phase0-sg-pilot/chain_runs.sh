#!/bin/bash
# Chain remaining Phase 0 runs after R004 (seed 42) completes.
cd "$(dirname "$0")"
PY=/Users/chenxutian/DRPIE/raw2perception/.venv/bin/python

# Wait for R004 to finish
while kill -0 8670 2>/dev/null; do sleep 60; done
echo "R004 done at $(date)" >> logs/chain.log

$PY src/train_pilot.py --config configs/config.yaml --system snn --seed 123 --output-dir results > logs/R005_seed123.log 2>&1
echo "R005 done at $(date)" >> logs/chain.log

$PY src/train_pilot.py --config configs/config.yaml --system snn --seed 456 --output-dir results > logs/R006_seed456.log 2>&1
echo "R006 done at $(date)" >> logs/chain.log

$PY src/train_pilot.py --config configs/config.yaml --system mu_law --seed 42 --output-dir results > logs/R006b_mulaw.log 2>&1
echo "R006b done at $(date)" >> logs/chain.log

echo "ALL RUNS COMPLETE at $(date)" >> logs/chain.log
