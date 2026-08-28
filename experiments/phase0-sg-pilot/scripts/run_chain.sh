#!/bin/bash
# Rerun all Phase 0 pilot runs after the encoder eval-bug fix.
cd "$(dirname "$0")/.."
PY=/Users/chenxutian/DRPIE/raw2perception/.venv/bin/python
mkdir -p logs
echo "chain start $(date)" >> logs/chain.log

$PY -u src/train_pilot.py --config configs/config.yaml --system snn --seed 42  \
    > logs/R004_seed42.log 2>&1 && echo "R004 done at $(date)" >> logs/chain.log
$PY -u src/train_pilot.py --config configs/config.yaml --system snn --seed 123 \
    > logs/R005_seed123.log 2>&1 && echo "R005 done at $(date)" >> logs/chain.log
$PY -u src/train_pilot.py --config configs/config.yaml --system snn --seed 456 \
    > logs/R006_seed456.log 2>&1 && echo "R006 done at $(date)" >> logs/chain.log
$PY -u src/train_pilot.py --config configs/config.yaml --system mu_law --seed 42 \
    > logs/R006b_mulaw.log 2>&1 && echo "R006b done at $(date)" >> logs/chain.log
echo "ALL RUNS COMPLETE at $(date)" >> logs/chain.log
