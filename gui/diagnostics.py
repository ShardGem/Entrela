"""Keep Python and native crash evidence across desktop launches without spawning console subprocesses."""

import faulthandler
import logging
import os
from pathlib import Path
import sys

_stream = None


def _safe_platform_summary() -> str:
    """Describe OS without calling platform.platform(), which can spawn cmd.exe on Windows."""
    if sys.platform == "win32":
        ver = sys.getwindowsversion()
        arch = os.environ.get("PROCESSOR_ARCHITECTURE", "x86_64")
        return f"Windows-{ver.major}.{ver.minor}.{ver.build}-{arch}"
    uname = getattr(os, "uname", None)
    if callable(uname):
        info = uname()
        return f"{info.sysname}-{info.release}-{info.machine}"
    return sys.platform


def enable_diagnostics():
    global _stream
    directory = Path.cwd() / "logs"
    try:
        directory.mkdir(exist_ok=True)
        _stream = (directory / "entrela-crash.log").open(
            "a", encoding="utf-8", buffering=1
        )
    except OSError:
        return
    from datetime import datetime, timezone
    from importlib.metadata import version, PackageNotFoundError

    _stream.write("\nEntrela launch " + datetime.now(timezone.utc).isoformat() + "\n")
    _stream.write(
        "Python: "
        + sys.version.replace("\n", " ")
        + "\nPlatform: "
        + _safe_platform_summary()
        + "\n"
    )
    for package in (
        "PySide6",
        "shiboken6",
        "matplotlib",
        "numpy",
        "qiskit",
        "qiskit-aer",
    ):
        try:
            _stream.write(package + ": " + version(package) + "\n")
        except PackageNotFoundError:
            pass
    _stream.flush()
    try:
        faulthandler.enable(file=_stream, all_threads=True)
    except (OSError, ValueError):
        pass
    previous = sys.excepthook

    def report(kind, value, traceback):
        import traceback as traceback_module

        try:
            traceback_module.print_exception(kind, value, traceback, file=_stream)
            _stream.flush()
        except OSError:
            pass
        if sys.stderr is not None:
            previous(kind, value, traceback)

    sys.excepthook = report
    handler = logging.StreamHandler(_stream)
    handler.setLevel(logging.ERROR)
    logging.getLogger().addHandler(handler)
