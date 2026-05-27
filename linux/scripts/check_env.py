#!/usr/bin/env python
import importlib
import os
from pathlib import Path
import glob
import sys


MODULES = [
    "numpy",
    "pandas",
    "scipy",
    "sklearn",
    "serial",
    "pylsl",
    "psychopy",
    "psychopy.gui",
    "psychopy.visual",
    "djitellopy",
]


def ensure_qt_library_path():
    if os.environ.get("BCI_LINUX_ENV_READY") == "1":
        return
    pattern = str(Path(sys.prefix) / "lib" / "python*" / "site-packages" / "PyQt6" / "Qt6" / "lib")
    matches = [path for path in glob.glob(pattern) if Path(path).is_dir()]
    if not matches:
        os.environ["BCI_LINUX_ENV_READY"] = "1"
        return
    qt_lib = matches[0]
    current = os.environ.get("LD_LIBRARY_PATH", "")
    paths = [item for item in current.split(":") if item]
    if qt_lib not in paths:
        os.environ["LD_LIBRARY_PATH"] = ":".join([qt_lib] + paths)
        os.environ["QT_PLUGIN_PATH"] = os.environ.get("QT_PLUGIN_PATH", "")
        os.environ["BCI_LINUX_ENV_READY"] = "1"
        os.execv(sys.executable, [sys.executable] + sys.argv)
    os.environ["BCI_LINUX_ENV_READY"] = "1"


def prepare_psychopy_home():
    root_dir = Path(__file__).resolve().parents[1]
    runtime_home = Path(os.environ.get("PSYCHOPY_HOME", root_dir / ".runtime" / "home"))
    try:
        runtime_home.mkdir(parents=True, exist_ok=True)
    except OSError:
        return
    os.environ["HOME"] = str(runtime_home)


def main():
    ensure_qt_library_path()
    prepare_psychopy_home()
    print("Python:", sys.version.replace("\n", " "))
    print("Executable:", sys.executable)
    print("HOME:", os.environ.get("HOME", ""))
    print("SSVEP_SCREEN:", os.environ.get("SSVEP_SCREEN", "0"))
    print("BCI_SAMPLE_RATE:", os.environ.get("BCI_SAMPLE_RATE", "500"))
    print()

    ok = True
    for module in MODULES:
        try:
            importlib.import_module(module)
            print(f"{module}: ok")
        except Exception as exc:
            ok = False
            print(f"{module}: missing ({type(exc).__name__}: {exc})")

    print()
    try:
        from serial.tools import list_ports
        ports = list(list_ports.comports())
        if ports:
            print("Serial ports:")
            for port in ports:
                print(f"  {port.device}\t{port.description}")
        else:
            print("Serial ports: none detected")
    except Exception as exc:
        ok = False
        print(f"Serial ports: unavailable ({type(exc).__name__}: {exc})")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
