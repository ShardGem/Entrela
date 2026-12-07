"""Escala global da interface (Ctrl+/Ctrl-/Ctrl+0) e responsividade ao monitor real."""

from __future__ import annotations

from PySide6.QtCore import QObject, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication


class ScaleController(QObject):
    MIN_FONT = 11
    MAX_FONT = 24
    DEFAULT_FONT = 15

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.recommended_font = self._detect_recommended_font()
        self.shortcuts: list[QShortcut] = []
        self._bind_shortcuts()

    def _detect_recommended_font(self) -> int:
        app = QApplication.instance()
        if app is None or app.platformName() in ("offscreen", "minimal"):
            return self.DEFAULT_FONT
        screen = app.primaryScreen()
        if screen is None:
            return self.DEFAULT_FONT
        geo = screen.availableGeometry()
        if geo.height() <= 780:
            return 14
        if geo.width() >= 2400 and geo.height() >= 1300:
            return 16
        return self.DEFAULT_FONT

    def adapt_window_to_monitor(self) -> None:
        """Dimensiona e centraliza a janela proporcionalmente ao monitor ativo."""
        app = QApplication.instance()
        if app is None or app.platformName() in ("offscreen", "minimal"):
            return
        screen = self.window.screen() or app.primaryScreen()
        if screen is None:
            return
        avail = screen.availableGeometry()
        if avail.width() < 800 or avail.height() < 600:
            return

        min_w = min(1020, max(860, avail.width() - 40))
        min_h = min(720, max(620, avail.height() - 48))
        self.window.setMinimumSize(min_w, min_h)

        if avail.width() <= 1440 or avail.height() <= 860:
            target_w = max(min_w, int(avail.width() * 0.95))
            target_h = max(min_h, int(avail.height() * 0.93))
        elif avail.width() >= 2200:
            target_w = min(1820, int(avail.width() * 0.82))
            target_h = min(1080, int(avail.height() * 0.84))
        else:
            target_w = min(1560, int(avail.width() * 0.88))
            target_h = min(940, int(avail.height() * 0.88))

        self.window.resize(target_w, target_h)
        frame = self.window.frameGeometry()
        frame.moveCenter(avail.center())
        self.window.move(frame.topLeft())

        if not self.window.settings.contains("appearance/font_size"):
            if self.recommended_font != self.window.page_settings.font_size.value():
                self.set_font_size(self.recommended_font, announce=False)

    def _bind_shortcuts(self) -> None:
        bindings = [
            ("Ctrl++", self.zoom_in),
            ("Ctrl+=", self.zoom_in),
            ("Ctrl+-", self.zoom_out),
            ("Ctrl+_", self.zoom_out),
            ("Ctrl+0", self.reset_zoom),
        ]
        for seq, callback in bindings:
            shortcut = QShortcut(QKeySequence(seq), self.window)
            shortcut.setContext(Qt.ApplicationShortcut)
            shortcut.activated.connect(callback)
            self.shortcuts.append(shortcut)

    @property
    def current_font_size(self) -> int:
        return int(self.window.page_settings.font_size.value())

    @property
    def percentage(self) -> int:
        return round(self.current_font_size * 100 / self.DEFAULT_FONT)

    def set_font_size(self, size: int, *, announce: bool = True) -> None:
        clamped = max(self.MIN_FONT, min(self.MAX_FONT, int(size)))
        spin = self.window.page_settings.font_size
        if spin.value() != clamped:
            spin.setValue(clamped)
        self.sync_indicator()
        if announce and self.window.statusBar() is not None:
            self.window.statusBar().showMessage(
                f"Escala da interface: {self.percentage}% ({clamped} px) · Ctrl+0 restaura 100%",
                3500,
            )

    def zoom_in(self) -> None:
        self.set_font_size(self.current_font_size + 1)

    def zoom_out(self) -> None:
        self.set_font_size(self.current_font_size - 1)

    def reset_zoom(self) -> None:
        self.set_font_size(self.recommended_font)

    def sync_indicator(self) -> None:
        topbar = getattr(self.window, "topbar", None)
        if topbar is not None and hasattr(topbar, "set_scale_percentage"):
            topbar.set_scale_percentage(self.percentage)
