"""Installed desktop entry point; assets are packaged beside the GUI."""

import io
import os
import subprocess
import sys


def _configure_clean_process_environment() -> None:
    """Prevent console flashes on Windows and protect null std streams under pythonw."""
    if sys.stdout is None:
        sys.stdout = io.StringIO()
    if sys.stderr is None:
        sys.stderr = io.StringIO()

    if sys.platform != "win32":
        return

    create_no_window = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    original_popen = subprocess.Popen
    if getattr(original_popen, "_entrela_no_window", False):
        return

    class _SilentPopen(original_popen):
        _entrela_no_window = True

        def __init__(self, *args, **kwargs):
            if "creationflags" not in kwargs or kwargs["creationflags"] == 0:
                kwargs["creationflags"] = create_no_window
            super().__init__(*args, **kwargs)

    subprocess.Popen = _SilentPopen
    os.environ.setdefault("MPLBACKEND", "QtAgg")


def main():
    _configure_clean_process_environment()

    from PySide6.QtCore import QSettings, QTimer
    from PySide6.QtWidgets import QApplication

    from gui.branding import configure_application_identity
    from gui.diagnostics import enable_diagnostics
    from gui.splash import SplashScreen

    enable_diagnostics()
    app = QApplication(sys.argv)
    configure_application_identity(app)
    reduce_motion = QSettings("Entrela", "TCC").value(
        "appearance/reduce_motion", False, type=bool
    )
    app.setProperty("entrelaReduceMotion", reduce_motion)

    splash = SplashScreen()
    splash.show()
    app.processEvents()

    state = {"window": None}
    headless = app.platformName() in ("offscreen", "minimal")
    # Let the event loop run the splash fade-in smoothly before heavy imports/widget creation.
    lead_in_ms = 0 if (headless or reduce_motion) else 650

    def _boot_main_window():
        splash.set_status("Carregando laboratório quântico...")
        app.processEvents()
        from gui.main_window import MainWindow

        window = MainWindow()
        state["window"] = window
        splash.set_status("Preparando espaço de trabalho...")
        # Guarantee at least 3 full seconds on screen plus smooth post-build animation.
        post_ready = 0 if (headless or reduce_motion) else 1400
        splash.finish_after_minimum(window, min_post_ready_ms=post_ready)

    QTimer.singleShot(lead_in_ms, _boot_main_window)
    return app.exec()
