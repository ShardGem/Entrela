"""Tela de abertura com fade-in fluido, permanência mínima de 3s e transição limpa."""

import math
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QElapsedTimer,
    QPointF,
    QPropertyAnimation,
    QTimer,
    Qt,
    Property,
)
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QSplashScreen,
    QVBoxLayout,
    QWidget,
)

from gui.branding import application_icon

_ASSETS = Path(__file__).resolve().parent / "assets"


class RotatingLogo(QWidget):
    def __init__(self, image_path, size=520, parent=None):
        super().__init__(parent)
        self.pixmap = QPixmap(image_path)
        self._angle = 0.0
        self.size_value = size
        self.setFixedSize(size, size)

        self.anim = QPropertyAnimation(self, b"angle")
        self.anim.setStartValue(0)
        self.anim.setEndValue(360)
        self.anim.setDuration(22000)
        self.anim.setLoopCount(-1)
        self.anim.setEasingCurve(QEasingCurve.Linear)

    def getAngle(self):
        return self._angle

    def setAngle(self, value):
        self._angle = value
        self.update()

    angle = Property(float, getAngle, setAngle)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.translate(self.width() / 2, self.height() / 2)
        painter.rotate(self._angle)
        painter.drawPixmap(
            -self.size_value // 2,
            -self.size_value // 2,
            self.size_value,
            self.size_value,
            self.pixmap,
        )


class QuantumBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._offset = 0.0
        self.animation = QPropertyAnimation(self, b"offset")
        self.animation.setDuration(18000)
        self.animation.setStartValue(0)
        self.animation.setEndValue(360)
        self.animation.setLoopCount(-1)
        self.animation.setEasingCurve(QEasingCurve.Linear)

    def getOffset(self):
        return self._offset

    def setOffset(self, value):
        self._offset = value
        self.update()

    offset = Property(float, getOffset, setOffset)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()

        gradient = QLinearGradient(0, 0, rect.width(), rect.height())
        gradient.setColorAt(0, QColor("#05080e"))
        gradient.setColorAt(0.55, QColor("#09111d"))
        gradient.setColorAt(1, QColor("#0e1a2b"))
        painter.fillRect(rect, gradient)

        pen = QPen(QColor(126, 200, 227, 11))
        pen.setWidth(1)
        painter.setPen(pen)
        spacing = 50
        for x in range(0, rect.width(), spacing):
            painter.drawLine(x, 0, x, rect.height())
        for y in range(0, rect.height(), spacing):
            painter.drawLine(0, y, rect.width(), y)

        center_x = rect.width() / 2
        center_y = rect.height() / 2
        painter.setPen(Qt.NoPen)

        particle_count = 90
        for i in range(particle_count):
            angle = math.radians(self._offset * (0.35 + i * 0.002) + i * 17)
            radius = 120 + (i * 7)
            wave = math.sin(math.radians(self._offset * 2 + i * 9)) * 30
            x = center_x + math.cos(angle) * (radius + wave)
            y = center_y + math.sin(angle) * (radius * 0.35)
            alpha = max(12, 130 - i)
            size = max(1.5, 4 - (i * 0.03))
            painter.setBrush(QColor(126, 200, 227, alpha))
            painter.drawEllipse(QPointF(x, y), size, size)

        glow_radius = 165
        for i in range(8):
            alpha = 20 - i * 2
            painter.setBrush(QColor(126, 200, 227, alpha))
            painter.drawEllipse(
                QPointF(center_x, center_y),
                glow_radius - i * 18,
                glow_radius - i * 18,
            )


class SplashScreen(QSplashScreen):
    DURATION_MS = 3000
    FADE_IN_MS = 950
    WINDOW_FADE_IN_MS = 320

    def __init__(self):
        pixmap = QPixmap(1100, 650)
        pixmap.fill(Qt.transparent)
        super().__init__(pixmap)

        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowIcon(application_icon())
        self._elapsed = QElapsedTimer()
        self._window = None
        self._window_fade = None
        self._minimum_post_ready_ms = 0
        self._completion_timer = QTimer(self)
        self._completion_timer.setSingleShot(True)
        self._completion_timer.setTimerType(Qt.PreciseTimer)
        self._completion_timer.timeout.connect(self._complete)

        self.container = QWidget(self)
        self.container.setGeometry(0, 0, 1100, 650)
        self.container.setStyleSheet("""
            QWidget {
                background-color: #080c12;
                border-radius: 28px;
                border: 1px solid rgba(126, 200, 227, 36);
            }
        """)

        self.bg = QuantumBackground(self.container)
        self.bg.setGeometry(0, 0, 1100, 650)

        overlay = QWidget(self.container)
        overlay.setGeometry(0, 0, 1100, 650)
        overlay.setStyleSheet("background: transparent; border: none;")

        layout = QVBoxLayout(overlay)
        layout.setContentsMargins(60, 40, 60, 36)
        layout.setSpacing(0)
        layout.addStretch()

        center_container = QWidget()
        center_container.setFixedSize(520, 520)
        center_container.setStyleSheet("background: transparent; border: none;")

        self.logo = RotatingLogo(
            str(_ASSETS / "entrela_logo.png"), size=520, parent=center_container
        )
        self.logo.move(0, 0)

        self.text = QLabel(center_container)
        text_pixmap = QPixmap(str(_ASSETS / "entrela_texto.png"))
        self.text.setPixmap(
            text_pixmap.scaled(520, 520, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        )
        self.text.setFixedSize(520, 520)
        self.text.setAlignment(Qt.AlignCenter)
        self.text.setStyleSheet("background: transparent; border: none;")
        self.text.move(0, 0)
        self.text.raise_()

        layout.addWidget(center_container, alignment=Qt.AlignCenter)
        layout.addStretch()

        self.loading = QLabel("Inicializando área de trabalho...")
        self.loading.setAlignment(Qt.AlignCenter)
        self.loading.setStyleSheet("""
            QLabel {
                color: #7EC8E3;
                font-size: 12px;
                font-family: "IBM Plex Sans", "Inter", "Segoe UI", sans-serif;
                font-weight: 500;
                letter-spacing: 2px;
                background: transparent;
                border: none;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(self.loading)

        self.fade = QPropertyAnimation(self, b"windowOpacity", self)
        self.fade.setDuration(self.FADE_IN_MS)
        self.fade.setStartValue(0.0)
        self.fade.setEndValue(1.0)
        self.fade.setEasingCurve(QEasingCurve.OutCubic)

        app = QApplication.instance()
        if app and not app.property("entrelaReduceMotion") and app.platformName() not in ("offscreen", "minimal"):
            self.setWindowOpacity(0.0)

        self._center_on_screen()

    def _center_on_screen(self):
        app = QApplication.instance()
        screen = app.primaryScreen() if app else None
        if screen is not None:
            geo = screen.availableGeometry()
            frame = self.frameGeometry()
            frame.moveCenter(geo.center())
            self.move(frame.topLeft())

    def set_status(self, message: str):
        self.loading.setText(message)

    def showEvent(self, event):
        if not self._elapsed.isValid():
            self._center_on_screen()
            self._elapsed.start()
            app = QApplication.instance()
            if app and not app.property("entrelaReduceMotion"):
                self.logo.anim.start()
                self.bg.animation.start()
                if app.platformName() not in ("offscreen", "minimal"):
                    self.setWindowOpacity(0.0)
                    self.fade.start()
                else:
                    self.setWindowOpacity(1.0)
            else:
                self.setWindowOpacity(1.0)
        super().showEvent(event)

    def remaining_ms(self):
        return max(0, self.DURATION_MS - self._elapsed.elapsed()) if self._elapsed.isValid() else self.DURATION_MS

    def finish_after_minimum(self, window, *, min_post_ready_ms: int = 0):
        """Mantém a splash visível pelo orçamento mínimo de 3s antes de exibir a janela."""
        self._window = window
        self._minimum_post_ready_ms = max(0, int(min_post_ready_ms))
        wait_ms = max(self.remaining_ms(), self._minimum_post_ready_ms)
        self._completion_timer.start(wait_ms)

    def _complete(self):
        if self.remaining_ms():
            self._completion_timer.start(self.remaining_ms())
            return
        self.stop_animations()
        if self._window is not None:
            app = QApplication.instance()
            animate = (
                app is not None
                and not app.property("entrelaReduceMotion")
                and app.platformName() not in ("offscreen", "minimal")
            )
            if animate:
                self._window.setWindowOpacity(0.0)
                self._window.show()
                self._window_fade = QPropertyAnimation(self._window, b"windowOpacity", self._window)
                self._window_fade.setDuration(self.WINDOW_FADE_IN_MS)
                self._window_fade.setStartValue(0.0)
                self._window_fade.setEndValue(1.0)
                self._window_fade.setEasingCurve(QEasingCurve.OutCubic)
                self._window_fade.start(QPropertyAnimation.DeleteWhenStopped)
            else:
                self._window.setWindowOpacity(1.0)
                self._window.show()
            self.finish(self._window)

    def stop_animations(self):
        self.fade.stop()
        self.logo.anim.stop()
        self.bg.animation.stop()
        self._completion_timer.stop()

    def closeEvent(self, event):
        self.stop_animations()
        super().closeEvent(event)
