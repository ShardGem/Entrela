"""Painel moderno de ajuda contextual focada por tópico (substitui rolagem em texto único)."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QSignalBlocker
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from gui.manual import HELP_TOPICS, resolve_help_topic
from gui.widgets.button import GhostButton, SecondaryButton
from gui.widgets.flow_layout import FlowLayout


class ContextualHelpPanel(QWidget):
    open_learning_requested = Signal()
    topic_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_key = "Início"
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 12)
        root.setSpacing(10)

        top_row = QHBoxLayout()
        top_row.setSpacing(6)
        selector_label = QLabel("Assunto:")
        selector_label.setObjectName("FieldLabel")
        self.topic_combo = QComboBox()
        self.topic_combo.setAccessibleName("Escolher tópico de ajuda contextual")
        for key, topic in HELP_TOPICS.items():
            self.topic_combo.addItem(f"{topic.title}", key)
        self.topic_combo.currentIndexChanged.connect(self._on_combo_changed)
        top_row.addWidget(selector_label)
        top_row.addWidget(self.topic_combo, 1)
        root.addLayout(top_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        card = QFrame()
        card.setObjectName("HelpCard")
        body = QVBoxLayout(card)
        body.setContentsMargins(16, 14, 16, 16)
        body.setSpacing(10)

        self.category_badge = QLabel()
        self.category_badge.setObjectName("TagPill")
        body.addWidget(self.category_badge, 0, Qt.AlignLeft)

        self.title_label = QLabel()
        self.title_label.setObjectName("PanelTitle")
        self.title_label.setWordWrap(True)
        self.title_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.addWidget(self.title_label)

        self.summary_label = QLabel()
        self.summary_label.setWordWrap(True)
        self.summary_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.addWidget(self.summary_label)

        self.formula_box = QFrame()
        self.formula_box.setObjectName("HelpFormulaBox")
        formula_layout = QVBoxLayout(self.formula_box)
        formula_layout.setContentsMargins(12, 8, 12, 8)
        formula_layout.setSpacing(2)
        formula_heading = QLabel("EXPRESSÃO / RELAÇÃO CHAVE")
        formula_heading.setObjectName("Eyebrow")
        self.formula_label = QLabel()
        self.formula_label.setObjectName("StateFormula")
        self.formula_label.setWordWrap(True)
        self.formula_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        formula_layout.addWidget(formula_heading)
        formula_layout.addWidget(self.formula_label)
        body.addWidget(self.formula_box)

        self.physics_heading = QLabel("Física e intuição")
        self.physics_heading.setObjectName("SectionTitle")
        self.physics_label = QLabel()
        self.physics_label.setWordWrap(True)
        self.physics_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.addWidget(self.physics_heading)
        body.addWidget(self.physics_label)

        self.impact_heading = QLabel("Efeito nos resultados e na Esfera de Bloch 3D")
        self.impact_heading.setObjectName("SectionTitle")
        self.impact_label = QLabel()
        self.impact_label.setWordWrap(True)
        self.impact_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.addWidget(self.impact_heading)
        body.addWidget(self.impact_label)

        self.limits_heading = QLabel("Faixa válida e recomendações")
        self.limits_heading.setObjectName("SectionTitle")
        self.limits_label = QLabel()
        self.limits_label.setObjectName("FieldHint")
        self.limits_label.setWordWrap(True)
        self.limits_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.addWidget(self.limits_heading)
        body.addWidget(self.limits_label)

        self.related_heading = QLabel("Tópicos relacionados")
        self.related_heading.setObjectName("FieldLabel")
        body.addWidget(self.related_heading)

        self.related_container = QWidget()
        self.related_flow = FlowLayout(self.related_container)
        self.related_flow.setContentsMargins(0, 0, 0, 0)
        self.related_flow.setSpacing(6)
        body.addWidget(self.related_container)

        body.addStretch(1)
        scroll.setWidget(card)
        root.addWidget(scroll, 1)

        footer = QHBoxLayout()
        self.open_learning_btn = SecondaryButton("Abrir Central Aprender completa")
        self.open_learning_btn.clicked.connect(self.open_learning_requested.emit)
        footer.addWidget(self.open_learning_btn, 1)
        root.addLayout(footer)

        self.show_topic("Início")

    def _on_combo_changed(self, index: int):
        key = self.topic_combo.itemData(index)
        if key:
            self.show_topic(key)

    def show_topic(self, topic_name: str):
        topic = resolve_help_topic(topic_name)
        self._current_key = topic.key
        idx = self.topic_combo.findData(topic.key)
        if idx >= 0:
            with QSignalBlocker(self.topic_combo):
                self.topic_combo.setCurrentIndex(idx)

        self.category_badge.setText(topic.category.upper())
        self.title_label.setText(topic.title)
        self.summary_label.setText(topic.summary)
        self.formula_label.setText(topic.formula)
        self.physics_label.setText(topic.physics)
        self.impact_label.setText(topic.simulator_impact)
        self.limits_label.setText(topic.limits)

        while self.related_flow.count():
            item = self.related_flow.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()

        has_related = bool(topic.related)
        self.related_heading.setVisible(has_related)
        self.related_container.setVisible(has_related)
        for rel_key in topic.related:
            if rel_key in HELP_TOPICS:
                rel = HELP_TOPICS[rel_key]
                btn = GhostButton(f"→ {rel.key}")
                btn.setToolTip(rel.title)
                btn.clicked.connect(lambda checked=False, k=rel_key: self.show_topic(k))
                self.related_flow.addWidget(btn)

        self.topic_changed.emit(topic.key)
