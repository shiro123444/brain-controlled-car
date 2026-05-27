#!/usr/bin/env bash

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  PYTHON_BIN="${PYTHON:-$ROOT_DIR/.venv/bin/python}"
else
  PYTHON_BIN="${PYTHON:-python}"
fi

prepare_psychopy_runtime() {
  local runtime_home="${PSYCHOPY_HOME:-$ROOT_DIR/.runtime/home}"
  mkdir -p "$runtime_home"
  export HOME="$runtime_home"

  local pyqt_lib
  for pyqt_lib in "$ROOT_DIR"/.venv/lib/python*/site-packages/PyQt6/Qt6/lib; do
    [[ -d "$pyqt_lib" ]] || continue
    case ":${LD_LIBRARY_PATH:-}:" in
      *":$pyqt_lib:"*) ;;
      *) export LD_LIBRARY_PATH="$pyqt_lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ;;
    esac
    break
  done
  export QT_PLUGIN_PATH="${QT_PLUGIN_PATH:-}"
}
