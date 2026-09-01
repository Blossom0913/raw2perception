#!/bin/bash
# run.sh — Phase 1 Pilot Entry Script (local MPS)
# Usage:
#   bash run.sh --stage {prepare|train|eval|chain|all}
#   bash run.sh --stage train --system snn --seed 42

set -e

STAGE="all"
SYSTEM="snn"
SEED=42
CONFIG="configs/config.yaml"
OUTPUT_DIR="results"
PY=python3

while [[ $# -gt 0 ]]; do
    case $1 in
        --stage) STAGE="$2"; shift 2 ;;
        --system) SYSTEM="$2"; shift 2 ;;
        --seed) SEED="$2"; shift 2 ;;
        --config) CONFIG="$2"; shift 2 ;;
        --output) OUTPUT_DIR="$2"; shift 2 ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

PROJ_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJ_DIR"

echo "=== Phase 1 Pilot (LOD Detection) ==="
echo "Stage: $STAGE | System: $SYSTEM | Seed: $SEED"

case $STAGE in
    prepare)
        $PY data/prepare_det.py \
            --phase0-data ../phase0-sg-pilot/data/LOD \
            --ann-dir "../phase0-sg-pilot/data/LOD/RAW-dark-Annotations(raw_version)" \
            --out-dir data
        ;;

    train)
        $PY src/train.py --config $CONFIG --system $SYSTEM \
            --seed $SEED --output-dir $OUTPUT_DIR
        ;;

    eval)
        $PY eval/evaluate.py \
            --results-json $OUTPUT_DIR/phase1_pilot_${SYSTEM}_seed${SEED}_train.json
        ;;

    chain)
        # SNN main + Direct control, seed 42, then acceptance on both
        bash run.sh --stage prepare
        $PY src/train.py --config $CONFIG --system snn --seed 42 --output-dir $OUTPUT_DIR
        $PY src/train.py --config $CONFIG --system direct --seed 42 --output-dir $OUTPUT_DIR
        $PY eval/evaluate.py --results-json $OUTPUT_DIR/phase1_pilot_snn_seed42_train.json
        $PY eval/evaluate.py --results-json $OUTPUT_DIR/phase1_pilot_direct_seed42_train.json
        ;;

    all)
        bash run.sh --stage prepare
        bash run.sh --stage train --system snn --seed 42
        bash run.sh --stage eval --system snn --seed 42
        bash run.sh --stage train --system direct --seed 42
        bash run.sh --stage eval --system direct --seed 42
        ;;

    *)
        echo "Unknown stage: $STAGE"
        echo "Valid: prepare, train, eval, chain, all"
        exit 1
        ;;
esac
