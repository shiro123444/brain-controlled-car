#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT_DIR/scripts/common.sh"
cd "$ROOT_DIR"

export CAR_PORT="${CAR_PORT:-/dev/rfcomm0}"
export BCI_SAMPLE_RATE="${BCI_SAMPLE_RATE:-500}"
export SSVEP_SCREEN="${SSVEP_SCREEN:-0}"
export SSVEP_WIDTH="${SSVEP_WIDTH:-1920}"
export SSVEP_HEIGHT="${SSVEP_HEIGHT:-1080}"
export SSVEP_FULLSCREEN="${SSVEP_FULLSCREEN:-1}"

prepare_psychopy_runtime
"$PYTHON_BIN" car/ssvep_car.py
