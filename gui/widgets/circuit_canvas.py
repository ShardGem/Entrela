"""Interactive 2D circuit diagrams built on Qt Graphics View (PySide6)."""

import math
from fractions import Fraction
from PySide6.QtCore import Qt, QRectF, QPointF, QSize, Signal
from PySide6.QtGui import QColor, QPen, QBrush, QPainter, QFont
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsItem,
    QSizePolicy,
)
from gui.theme import PALETTE
from core.circuit_document import GATE_HELP

LEFT, TOP, WIRE, COLUMN = 116, 78, 68, 100
GATE_DRAG_MIME = "application/x-entrela-gate-name"


def _canvas_font(point_size: int, weight=QFont.Normal) -> QFont:
    app = QApplication.instance()
    family = app.font().family() if app is not None else "IBM Plex Sans"
    font = QFont(family, point_size)
    font.setWeight(weight)
    return font


def angle_label(value):
    fraction = Fraction(float(value) / math.pi).limit_denominator(16)
    if abs(float(fraction) * math.pi - value) < 1e-8 and fraction:
        numerator, denominator = fraction.numerator, fraction.denominator
        sign = "−" if numerator < 0 else ""
        return (
            sign
            + ("" if abs(numerator) == 1 else str(abs(numerator)))
            + "π"
            + ("" if denominator == 1 else "/" + str(denominator))
        )
    return f"{value:.4g}"


class GateItem(QGraphicsItem):
    def __init__(self, operation, index, column, view):
        super().__init__()
        self.operation = operation
        self.index = index
        self.column = column
        self.view = view
        self.setPos(LEFT + column * COLUMN, 0)
        self.setData(0, index)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemIsFocusable)
        self.setFlag(QGraphicsItem.ItemIsMovable, view.editable)
        self.setAcceptHoverEvents(True)
        self.hover = False
        self._press_pos = QPointF(LEFT + column * COLUMN, 0)
        self._grabbed_slot = 0
        qs = operation["qubits"]
        self.low = TOP + min(qs) * WIRE
        self.high = TOP + max(qs) * WIRE
        display_name = "CNOT (CX)" if operation["name"] == "cx" else (
            "Toffoli (CCX)" if operation["name"] == "ccx" else operation["name"].upper()
        )
        self.setToolTip(
            f"Operação {index + 1}: {display_name}\n"
            + GATE_HELP.get(
                operation["name"],
                "Operação sintetizada do circuito; consulte os parâmetros na inspeção.",
            )
            + f"\nQubits: {', '.join('q' + str(q) for q in qs)}\nParâmetros (rad): {operation.get('parameters', [])}\n"
            + (
                "Arraste na vertical para trocar de qubit ou na horizontal para reordenar."
                if view.editable
                else "Clique para inspecionar."
            )
        )

    def boundingRect(self):
        return QRectF(-44, self.low - 30, 88, self.high - self.low + 62)

    def hoverEnterEvent(self, event):
        self.hover = True
        if self.view.editable:
            self.setCursor(Qt.OpenHandCursor)
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.hover = False
        self.unsetCursor()
        self.update()
        super().hoverLeaveEvent(event)

    def paint(self, painter, option, widget=None):
        painter.setRenderHint(QPainter.Antialiasing)
        op = self.operation
        name = op["name"]
        qs = op["qubits"]
        color = PALETTE.q2 if op.get("stage") == "preparation" else PALETTE.primary
        if name in ("cx", "cy", "cz", "ch", "ccx"):
            color = PALETTE.q3 if not self.isSelected() else PALETTE.primary
        if name == "measure":
            color = PALETTE.success
        pen = QPen(QColor(color), 2.5 if self.isSelected() else 1.5)
        painter.setPen(pen)
        painter.setBrush(
            QColor(
                PALETTE.surface_active
                if self.isSelected() or self.hover
                else PALETTE.surface
            )
        )
        ys = [TOP + q * WIRE for q in qs]
        if len(ys) > 1:
            painter.drawLine(0, int(min(ys)), 0, int(max(ys)))
        if name in ("cx", "cy", "cz", "ch", "ccx"):
            for y in ys[:-1]:
                painter.setBrush(QColor(color))
                painter.drawEllipse(QRectF(-5.5, y - 5.5, 11, 11))
            y = ys[-1]
            painter.setBrush(QColor(PALETTE.surface_active if self.isSelected() else PALETTE.surface))
            if name in ("cx", "ccx"):
                painter.drawEllipse(QRectF(-16, y - 16, 32, 32))
                painter.drawLine(-10, y, 10, y)
                painter.drawLine(0, y - 10, 0, y + 10)
                painter.setFont(_canvas_font(7, QFont.DemiBold))
                painter.setPen(QColor(PALETTE.text_muted))
                label_txt = "CNOT" if name == "cx" else "CCNOT"
                painter.drawText(QRectF(-30, y + 17, 60, 13), Qt.AlignCenter, label_txt)
                painter.setPen(pen)
            else:
                painter.drawRoundedRect(QRectF(-22, y - 20, 44, 40), 6, 6)
                painter.setFont(_canvas_font(10, QFont.DemiBold))
                painter.drawText(
                    QRectF(-22, y - 20, 44, 40), Qt.AlignCenter, name[-1].upper()
                )
        elif name == "swap":
            for y in ys:
                painter.drawLine(-10, y - 10, 10, y + 10)
                painter.drawLine(-10, y + 10, 10, y - 10)
        else:
            for y in ys:
                painter.setBrush(
                    QColor(
                        PALETTE.surface_active if self.isSelected() or self.hover else PALETTE.surface
                    )
                )
                painter.drawRoundedRect(QRectF(-36, y - 23, 72, 46), 7, 7)
                painter.setFont(_canvas_font(10, QFont.DemiBold))
                painter.setPen(QColor(PALETTE.text))
                shown = "M" if name == "measure" else name.upper()
                text_rect = QRectF(-34, y - 19, 68, 22) if (self.view.show_parameters and op.get("parameters")) else QRectF(-34, y - 20, 68, 40)
                painter.drawText(text_rect, Qt.AlignCenter, shown)
                painter.setPen(pen)
                if self.view.show_parameters and op.get("parameters"):
                    painter.setFont(_canvas_font(8))
                    painter.setPen(QColor(PALETTE.text_muted))
                    text = ", ".join(angle_label(v) for v in op["parameters"])
                    text = painter.fontMetrics().elidedText(text, Qt.ElideRight, 64)
                    painter.drawText(QRectF(-34, y + 3, 68, 18), Qt.AlignCenter, text)
                    painter.setPen(pen)
        if self.isSelected() or self.hasFocus():
            painter.setPen(QPen(QColor(PALETTE.primary), 1.3, Qt.DashLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(self.boundingRect(), 8, 8)

    def mousePressEvent(self, event):
        self._press_pos = QPointF(self.pos())
        if self.view.editable:
            self.setCursor(Qt.ClosedHandCursor)
        qs = self.operation.get("qubits") or [0]
        click_y = event.pos().y()
        self._grabbed_slot = min(
            range(len(qs)),
            key=lambda idx: abs((TOP + qs[idx] * WIRE) - click_y),
        )
        self.setFocus(Qt.MouseFocusReason)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        pos = QPointF(self.pos())
        self.setPos(self._press_pos)
        if self.view.editable:
            self.setCursor(Qt.OpenHandCursor)
        super().mouseReleaseEvent(event)
        if not self.view.editable:
            return

        dx = pos.x() - self._press_pos.x()
        dy = pos.y() - self._press_pos.y()
        moved_col = abs(dx) > COLUMN * 0.3
        qubit_delta = round(dy / WIRE) if abs(dy) > WIRE * 0.32 else 0

        target_col = self.index
        if moved_col and self.view.total_operations > 0:
            target_col = self.view.offset + round((pos.x() - LEFT) / COLUMN)
            target_col = max(0, min(self.view.total_operations - 1, target_col))

        if qubit_delta != 0 and self.view.num_qubits > 1:
            qs = self.operation.get("qubits") or [0]
            slot = min(self._grabbed_slot, len(qs) - 1)
            new_qubit = max(0, min(self.view.num_qubits - 1, qs[slot] + qubit_delta))
            if new_qubit != qs[slot] or target_col != self.index:
                self.view.gate_relocated.emit(self.index, target_col, slot, new_qubit)
                return

        if target_col != self.index:
            self.view.move_requested.emit(self.index, target_col)


class CircuitCanvas(QGraphicsView):
    operation_selected = Signal(int)
    operations_selected = Signal(list)
    move_requested = Signal(int, int)
    gate_relocated = Signal(int, int, int, int)
    gate_dropped = Signal(str, int, int)
    wire_selected = Signal(int)
    zoom_changed = Signal(int)

    def __init__(self, parent=None, editable=False):
        super().__init__(parent)
        self.editable = editable
        self.show_parameters = True
        self.offset = 0
        self.total_operations = 0
        self.active_qubit = 0
        self._drop_preview: tuple[int, int, str] | None = None
        self.scene_model = QGraphicsScene(self)
        self.setScene(self.scene_model)
        self.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(260, 240)
        self.setAcceptDrops(bool(editable))
        self.viewport().setAcceptDrops(bool(editable))
        self.scene_model.selectionChanged.connect(self._selection)
        self.setToolTip(
            "Clique num fio q0/q1… para escolher o alvo · arraste portas da paleta para qualquer fio · roda: zoom"
            + (" · arraste uma porta na vertical/horizontal para mover de qubit ou reordenar" if self.editable else " · consulta sem edição")
        )
        self.description = "Circuito Entrela"
        self.operations = []
        self.num_qubits = 2
        self._keyboard_index = None
        self._selection_anchor = None
        self._wire_press_pos = None
        self.setAccessibleName("Desenho do circuito quântico")
        self.setAccessibleDescription("Use as setas para selecionar portas em ordem de execução. Arraste portas para mudar de qubit ou coluna.")
        self.refresh_theme()

    def sizeHint(self):
        return QSize(860, 420)

    def minimumSizeHint(self):
        return QSize(260, 240)

    def set_active_qubit(self, qubit: int):
        clamped = max(0, min(max(0, self.num_qubits - 1), int(qubit)))
        if clamped != self.active_qubit:
            self.active_qubit = clamped
            self._redraw_preserving_selection()

    def _redraw_preserving_selection(self):
        selection = self.scene_model.selectedItems()
        indexes = [item.data(0) for item in selection]
        self.set_operations(
            self.operations, self.num_qubits, self.offset, self.total_operations
        )
        if indexes:
            self.select_operations(indexes)

    def refresh_theme(self):
        self.setBackgroundBrush(QBrush(QColor(PALETTE.bg)))
        self.scene_model.setBackgroundBrush(QBrush(QColor(PALETTE.bg)))
        selection = self.scene_model.selectedItems()
        indexes = [item.data(0) for item in selection]
        if self.operations or self.num_qubits:
            self.set_operations(
                self.operations, self.num_qubits, self.offset, self.total_operations
            )
            if indexes:
                self.select_operations(indexes)

    def _scene_to_wire_and_col(self, scene_pos: QPointF) -> tuple[int, int]:
        q = max(0, min(max(0, self.num_qubits - 1), round((scene_pos.y() - TOP) / WIRE)))
        col = max(0, min(len(self.operations), round((scene_pos.x() - LEFT + COLUMN * 0.35) / COLUMN)))
        return q, self.offset + col

    def mousePressEvent(self, event):
        if self.editable and event.button() == Qt.LeftButton:
            item = self.itemAt(event.position().toPoint())
            if not isinstance(item, GateItem):
                self._wire_press_pos = event.position().toPoint()
            else:
                self._wire_press_pos = None
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        press_pos = self._wire_press_pos
        self._wire_press_pos = None
        super().mouseReleaseEvent(event)
        if (
            self.editable
            and press_pos is not None
            and event.button() == Qt.LeftButton
            and (event.position().toPoint() - press_pos).manhattanLength() < 8
        ):
            scene_pos = self.mapToScene(event.position().toPoint())
            if TOP - WIRE * 0.55 <= scene_pos.y() <= TOP + (self.num_qubits - 1) * WIRE + WIRE * 0.55:
                q = max(0, min(self.num_qubits - 1, round((scene_pos.y() - TOP) / WIRE)))
                self.set_active_qubit(q)
                self.wire_selected.emit(q)

    def dragEnterEvent(self, event):
        if self.editable and event.mimeData().hasFormat(GATE_DRAG_MIME):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if self.editable and event.mimeData().hasFormat(GATE_DRAG_MIME):
            gate_name = bytes(event.mimeData().data(GATE_DRAG_MIME)).decode("utf-8", errors="ignore")
            scene_pos = self.mapToScene(event.position().toPoint())
            q, col = self._scene_to_wire_and_col(scene_pos)
            preview = (q, col, gate_name)
            if preview != self._drop_preview:
                self._drop_preview = preview
                self.viewport().update()
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dragLeaveEvent(self, event):
        if self._drop_preview is not None:
            self._drop_preview = None
            self.viewport().update()
        super().dragLeaveEvent(event)

    def dropEvent(self, event):
        if self.editable and event.mimeData().hasFormat(GATE_DRAG_MIME):
            gate_name = bytes(event.mimeData().data(GATE_DRAG_MIME)).decode("utf-8", errors="ignore").strip()
            scene_pos = self.mapToScene(event.position().toPoint())
            q, col = self._scene_to_wire_and_col(scene_pos)
            self._drop_preview = None
            self.set_active_qubit(q)
            self.wire_selected.emit(q)
            self.viewport().update()
            if gate_name:
                self.gate_dropped.emit(gate_name, q, col)
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        if self._drop_preview is not None and self.editable:
            q, col, gate_name = self._drop_preview
            local_col = max(0, col - self.offset)
            x = LEFT + local_col * COLUMN - (COLUMN * 0.42 if local_col < len(self.operations) else 0)
            y = TOP + q * WIRE
            painter.save()
            painter.setRenderHint(QPainter.Antialiasing)
            pen = QPen(QColor(PALETTE.primary), 2, Qt.DashLine)
            painter.setPen(pen)
            fill = QColor(PALETTE.primary)
            fill.setAlpha(45)
            painter.setBrush(fill)
            box = QRectF(x - 34, y - 22, 68, 44)
            painter.drawRoundedRect(box, 7, 7)
            painter.setFont(_canvas_font(9, QFont.DemiBold))
            painter.setPen(QColor(PALETTE.text))
            shown = "CNOT" if gate_name == "cx" else gate_name.upper()
            painter.drawText(box, Qt.AlignCenter, f"{shown} → q{q}")
            painter.restore()

    def _selection(self):
        items = self.scene_model.selectedItems()
        focus = self.scene_model.focusItem()
        self._keyboard_index = (
            focus.index
            if isinstance(focus, GateItem) and focus.isSelected()
            else max((item.index for item in items), default=None)
        )
        self._selection_anchor = self._keyboard_index
        self.operations_selected.emit(sorted(item.data(0) for item in items))
        if items:
            self.operation_selected.emit(items[0].data(0))

    def set_operations(self, operations, num_qubits, offset=0, total=None):
        self.operations = list(operations)
        self.num_qubits = num_qubits
        self.active_qubit = max(0, min(max(0, num_qubits - 1), self.active_qubit))
        self.offset = offset
        self.total_operations = total if total is not None else len(operations)
        self.scene_model.blockSignals(True)
        self.scene_model.clear()
        width = max(800, LEFT + len(operations) * COLUMN + 90)
        height = TOP + num_qubits * WIRE + 85
        self.setSceneRect(0, 0, width, height)
        for q in range(num_qubits):
            y = TOP + q * WIRE
            is_target = self.editable and q == self.active_qubit
            if is_target:
                band = QColor(PALETTE.primary)
                band.setAlpha(20)
                self.scene_model.addRect(
                    QRectF(6, y - 24, width - 24, 48),
                    QPen(Qt.NoPen),
                    QBrush(band),
                )
            wire_color = PALETTE.primary if is_target else PALETTE.border_strong
            self.scene_model.addLine(
                LEFT - 52,
                y,
                width - 30,
                y,
                QPen(QColor(wire_color), 1.8 if is_target else 1.2),
            )
            prefix = "▸ " if is_target else ""
            label = self.scene_model.addText(
                f"{prefix}q{q} |0⟩", _canvas_font(10, QFont.DemiBold)
            )
            q_color = getattr(PALETTE, f"q{min(6, q + 1)}")
            label.setDefaultTextColor(QColor(PALETTE.primary if is_target else q_color))
            label.setPos(8 if is_target else 14, y - 14)

        bus = TOP + num_qubits * WIRE + 22
        for delta in (0, 4):
            self.scene_model.addLine(
                LEFT - 52,
                bus + delta,
                width - 30,
                bus + delta,
                QPen(QColor(PALETTE.text_dim), 1),
            )
        label = self.scene_model.addText(f"c[{num_qubits}]", _canvas_font(9))
        label.setDefaultTextColor(QColor(PALETTE.text_muted))
        label.setPos(14, bus - 12)
        previous = None
        for column, op in enumerate(operations):
            stage = (op.get("stage"), op.get("step"))
            if stage != previous:
                title = {
                    "preparation": "Preparação",
                    "evolution": "Passo",
                    "measurement": "Medição",
                }.get(stage[0], "Portas")
                if stage[0] == "evolution":
                    title += f" {stage[1]}"
                text = self.scene_model.addText(title, _canvas_font(8))
                text.setDefaultTextColor(QColor(PALETTE.text_dim))
                text.setPos(LEFT + column * COLUMN - 35, 16)
            previous = stage
            self.scene_model.addItem(GateItem(op, offset + column, column, self))
            if op["name"] == "measure":
                x = LEFT + column * COLUMN
                y = TOP + op["qubits"][0] * WIRE + 25
                self.scene_model.addLine(
                    x, y, x, bus, QPen(QColor(PALETTE.success), 1.2, Qt.DashLine)
                )
                text = self.scene_model.addText(
                    str(op["qubits"][0]), _canvas_font(8)
                )
                text.setDefaultTextColor(QColor(PALETTE.success))
                text.setPos(x + 3, bus - 20)
        self.scene_model.blockSignals(False)

    def select_operation(self, index):
        self.select_operations([index])

    def select_operations(self, indexes):
        indexes = set(indexes)
        self._keyboard_index = max(indexes, default=None)
        self._selection_anchor = self._keyboard_index
        self.scene_model.blockSignals(True)
        for item in self.scene_model.items():
            if isinstance(item, GateItem):
                chosen = item.index in indexes
                item.setSelected(chosen)
                if chosen:
                    self.ensureVisible(item)
        self.scene_model.blockSignals(False)

    def keyPressEvent(self, event):
        previous = (Qt.Key_Left, Qt.Key_Up)
        following = (Qt.Key_Right, Qt.Key_Down)
        navigation = (*previous, *following, Qt.Key_Home, Qt.Key_End)
        if (
            event.key() not in navigation
            or not self.operations
            or event.modifiers() & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier)
        ):
            super().keyPressEvent(event)
            return
        first, last = self.offset, self.offset + len(self.operations) - 1
        current = self._keyboard_index
        if event.key() == Qt.Key_Home:
            target = first
        elif event.key() == Qt.Key_End:
            target = last
        elif current is None:
            target = last if event.key() in previous else first
        else:
            target = max(first, min(last, current + (-1 if event.key() in previous else 1)))
        anchor = self._selection_anchor
        extending = bool(event.modifiers() & Qt.ShiftModifier)
        indexes = (
            list(range(min(anchor, target), max(anchor, target) + 1))
            if extending and anchor is not None
            else [target]
        )
        self.select_operations(indexes)
        self._keyboard_index = target
        self._selection_anchor = anchor if extending and anchor is not None else target
        item = next(
            (
                item
                for item in self.scene_model.items()
                if isinstance(item, GateItem) and item.index == target
            ),
            None,
        )
        if item:
            item.setFocus(Qt.OtherFocusReason)
            self.ensureVisible(item)
        self.operations_selected.emit(indexes)
        self.operation_selected.emit(target)
        event.accept()

    def set_zoom(self, percent):
        factor = max(0.35, min(2.5, percent / 100))
        self.resetTransform()
        self.scale(factor, factor)
        self.zoom_changed.emit(round(factor * 100))

    def fit_circuit(self):
        ratio = min(
            self.viewport().width() / self.sceneRect().width(),
            self.viewport().height() / self.sceneRect().height(),
        )
        self.set_zoom(round(max(0.35, min(1.5, ratio * 0.95)) * 100))
        self.centerOn(self.sceneRect().center())

    def wheelEvent(self, event):
        steps = (
            event.angleDelta().y() / 120
            if event.angleDelta().y()
            else event.pixelDelta().y() / 120
        )
        self.set_zoom(
            round(self.transform().m11() * 100 * math.exp(max(-4, min(4, steps)) * 0.1))
        )
        event.accept()

    def export_svg(self, path):
        from PySide6.QtSvg import QSvgGenerator

        generator = QSvgGenerator()
        generator.setFileName(str(path))
        generator.setTitle("Entrela · Circuito quântico")
        generator.setDescription(self.description)
        generator.setSize(self.sceneRect().size().toSize())
        generator.setViewBox(self.sceneRect())
        painter = QPainter(generator)
        try:
            self.scene_model.render(painter)
        finally:
            painter.end()
