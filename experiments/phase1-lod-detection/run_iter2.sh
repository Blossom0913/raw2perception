#!/bin/bash
# iter2 — extended training (40 epochs), SNN + Direct, seed 42
set -e
cd "$(dirname "$0")"
PY=python3

$PY src/train.py --config configs/config_iter2.yaml --system snn \
    --seed 42 --output-dir results_iter2
$PY src/train.py --config configs/config_iter2.yaml --system direct \
    --seed 42 --output-dir results_iter2
$PY eval/evaluate.py --results-json results_iter2/phase1_pilot_snn_seed42_train.json
$PY eval/evaluate.py --results-json results_iter2/phase1_pilot_direct_seed42_train.json
