#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT_DIR/scripts/common.sh"
cd "$ROOT_DIR"

PORT="${BCIDUINO_PORT:-/dev/ttyUSB0}"
RATE="${BCI_SAMPLE_RATE:-500}"

export BCIDUINO_PORT="$PORT"
export BCI_SAMPLE_RATE="$RATE"
"$PYTHON_BIN" bci_lsl_bridge_v2.py
