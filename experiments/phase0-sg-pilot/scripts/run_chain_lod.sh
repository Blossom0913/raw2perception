#!/bin/bash
# LOD real-data Phase 0 re-run: 3 SNN seeds + 1 μ-law control.
# Config: configs/config_lod.yaml (identical hyperparams to frozen config.yaml;
# only data source differs). Output: results_lod/, logs/LOD_*.log
cd "$(dirname "$0")/.."
PY=/Users/chenxutian/DRPIE/raw2perception/.venv/bin/python
mkdir -p logs results_lod
echo "LOD chain start $(date)" >> logs/chain_lod.log

$PY -u src/train_pilot.py --config configs/config_lod.yaml --system snn --seed 42  \
    --output-dir results_lod > logs/LOD_R004L_seed42.log 2>&1 && echo "R004L done at $(date)" >> logs/chain_lod.log
$PY -u src/train_pilot.py --config configs/config_lod.yaml --system snn --seed 123 \
    --output-dir results_lod > logs/LOD_R005L_seed123.log 2>&1 && echo "R005L done at $(date)" >> logs/chain_lod.log
$PY -u src/train_pilot.py --config configs/config_lod.yaml --system snn --seed 456 \
    --output-dir results_lod > logs/LOD_R006L_seed456.log 2>&1 && echo "R006L done at $(date)" >> logs/chain_lod.log
$PY -u src/train_pilot.py --config configs/config_lod.yaml --system mu_law --seed 42 \
    --output-dir results_lod > logs/LOD_R006Lb_mulaw.log 2>&1 && echo "R006Lb done at $(date)" >> logs/chain_lod.log
echo "ALL LOD RUNS COMPLETE at $(date)" >> logs/chain_lod.log
