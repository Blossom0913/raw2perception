#!/bin/bash
# run.sh — Phase 0 Pilot Entry Script
# Usage:
#   bash run.sh --stage {prepare|train|eval|all}
#   bash run.sh --system {snn|mu_law} --seed 42
#   bash run.sh --stage all --system snn  # Run all SNN seeds

set -e

# Default values
STAGE="all"
SYSTEM="snn"
SEED=42
GPU_IDS="0,1"
DATA_DIR=""
CONFIG="configs/config.yaml"
OUTPUT_DIR="results"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --stage) STAGE="$2"; shift 2 ;;
        --system) SYSTEM="$2"; shift 2 ;;
        --seed) SEED="$2"; shift 2 ;;
        --gpus) GPU_IDS="$2"; shift 2 ;;
        --data-dir) DATA_DIR="$2"; shift 2 ;;
        --config) CONFIG="$2"; shift 2 ;;
        --output) OUTPUT_DIR="$2"; shift 2 ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

PROJ_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJ_DIR"

echo "=== Phase 0 Pilot ==="
echo "Stage: $STAGE | System: $SYSTEM | Seed: $SEED | GPUs: $GPU_IDS"

export CUDA_VISIBLE_DEVICES=$GPU_IDS

case $STAGE in
    prepare)
        echo ">>> Data Preparation"
        EXTRA_ARGS=""
        [ -n "$DATA_DIR" ] && EXTRA_ARGS="--data-dir $DATA_DIR"
        python data/prepare.py $EXTRA_ARGS --download
        ;;

    train)
        echo ">>> Training ($SYSTEM, seed=$SEED)"
        EXTRA_ARGS=""
        [ -n "$DATA_DIR" ] && EXTRA_ARGS="--data-dir $DATA_DIR"
        python src/train_pilot.py \
            --config $CONFIG \
            --system $SYSTEM \
            --seed $SEED \
            --output-dir $OUTPUT_DIR \
            $EXTRA_ARGS
        ;;

    eval)
        echo ">>> Evaluation ($SYSTEM, seed=$SEED)"
        CKPT="checkpoints/best_${SYSTEM}_seed${SEED}.pt"
        if [ ! -f "$CKPT" ]; then
            echo "Warning: checkpoint $CKPT not found, using results from training"
            python eval/evaluate.py \
                --results-dir $OUTPUT_DIR \
                --system $SYSTEM
        else
            python eval/evaluate.py \
                --checkpoint $CKPT \
                --config $CONFIG \
                --system $SYSTEM \
                --seed $SEED
        fi
        ;;

    all-snn)
        echo ">>> Running all SNN seeds (42, 123, 456)"
        for SEED in 42 123 456; do
            echo "--- SNN seed=$SEED ---"
            python src/train_pilot.py \
                --config $CONFIG \
                --system snn \
                --seed $SEED \
                --output-dir $OUTPUT_DIR
        done
        # Aggregate
        python eval/evaluate.py \
            --results-dir $OUTPUT_DIR \
            --system snn
        ;;

    all)
        echo ">>> Full pipeline: prepare → train (all seeds) → aggregate"
        # 1. Prepare data
        EXTRA_ARGS=""
        [ -n "$DATA_DIR" ] && EXTRA_ARGS="--data-dir $DATA_DIR"
        python data/prepare.py $EXTRA_ARGS --download

        # 2. Train SNN (3 seeds)
        for SEED in 42 123 456; do
            echo "--- SNN seed=$SEED ---"
            python src/train_pilot.py \
                --config $CONFIG \
                --system snn \
                --seed $SEED \
                --output-dir $OUTPUT_DIR \
                $EXTRA_ARGS
        done

        # 3. Train control (μ-law, 1 seed)
        echo "--- μ-law control seed=42 ---"
        python src/train_pilot.py \
            --config $CONFIG \
            --system mu_law \
            --seed 42 \
            --output-dir $OUTPUT_DIR \
            $EXTRA_ARGS

        # 4. Aggregate
        echo "--- Aggregating results ---"
        python eval/evaluate.py \
            --results-dir $OUTPUT_DIR \
            --system snn
        python eval/evaluate.py \
            --results-dir $OUTPUT_DIR \
            --system mu_law

        echo "=== Phase 0 Pilot Complete ==="
        ;;

    *)
        echo "Unknown stage: $STAGE"
        echo "Valid stages: prepare, train, eval, all-snn, all"
        exit 1
        ;;
esac
