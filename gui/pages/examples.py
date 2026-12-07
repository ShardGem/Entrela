import unicodedata
from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QSplitter,
    QVBoxLayout,
    QWidget,
)
from gui.pages.base import PageBase
from gui.widgets.button import PrimaryButton, SecondaryButton
from gui.widgets.flow_layout import FlowLayout
from gui.widgets.preparation_preview import PreparationPreview
from gui.design_system import Surface
from core.examples import EXAMPLES, get_example


def normalized(text):
    return "".join(
        c for c in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(c)
    )


def _info_section(eyebrow: str, title: str) -> tuple[QFrame, QLabel]:
    box = QFrame()
    box.setObjectName("ExampleSectionCard")
    layout = QVBoxLayout(box)
    layout.setContentsMargins(14, 12, 14, 12)
    layout.setSpacing(6)
    tag = QLabel(eyebrow.upper())
    tag.setObjectName("Eyebrow")
    heading = QLabel(title)
    heading.setObjectName("SectionTitle")
    heading.setWordWrap(True)
    body = QLabel()
    body.setWordWrap(True)
    body.setTextInteractionFlags(Qt.TextSelectableByMouse)
    layout.addWidget(tag)
    layout.addWidget(heading)
    layout.addWidget(body)
    layout.addStretch(1)
    return box, body


class ExamplesPage(PageBase):
    example_requested = Signal(str)
    run_example_requested = Signal(str)
    tutorial_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(
            "Galeria de experimentos guiados",
            "Explore cenários físicos comentados, entenda os resultados esperados e execute em um clique.",
            parent,
        )
        self.current_example_id = None

        filters = QHBoxLayout()
        filters.setSpacing(10)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar Bell, emaranhamento, Rabi, Ising, ruído térmico, T1/T2…")
        self.search.setClearButtonEnabled(True)
        self.level_filter = QComboBox()
        self.level_filter.addItems(["Todos os níveis", "Iniciante", "Intermediário", "Avançado"])
        filters.addWidget(self.search, 1)
        filters.addWidget(self.level_filter)
        self.body().addLayout(filters)

        self.list = QListWidget()
        self.list.setWordWrap(True)
        self.list.setMinimumWidth(260)
        self.list.setMinimumHeight(230)

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setHandleWidth(4)
        self.splitter.addWidget(self.list)

        card = Surface()
        card.body().setSpacing(12)

        # Cabeçalho rico do experimento selecionado
        header_row = QVBoxLayout()
        header_row.setSpacing(6)
        self.title_label = QLabel()
        self.title_label.setObjectName("PageTitle")
        self.title_label.setWordWrap(True)
        header_row.addWidget(self.title_label)

        self.tags_widget = QWidget()
        self.tags_flow = FlowLayout(self.tags_widget)
        self.tags_flow.setContentsMargins(0, 0, 0, 0)
        self.tags_flow.setSpacing(6)
        header_row.addWidget(self.tags_widget)

        self.details = QLabel()
        self.details.setObjectName("LeadText")
        self.details.setWordWrap(True)
        self.details.setTextInteractionFlags(Qt.TextSelectableByMouse)
        header_row.addWidget(self.details)
        card.body().addLayout(header_row)

        # Ações principais imediatas no topo para não exigir rolagem
        actions_bar = FlowLayout()
        actions_bar.setSpacing(10)
        self.btn_run_now = PrimaryButton("Executar agora e ver resultados", icon="play")
        self.btn_run_now.setToolTip(
            "Cria uma cópia deste experimento e já executa a simulação imediatamente, abrindo as estatísticas e a Esfera de Bloch 3D."
        )
        self.btn_run_now.clicked.connect(
            lambda: self.run_example_requested.emit(self.current_example_id)
            if self.current_example_id
            else None
        )
        self.btn_try = SecondaryButton("Abrir cópia para editar parâmetros")
        self.btn_try.setToolTip(
            "Carrega os parâmetros na bancada de configuração sem executar ainda, permitindo ajustar qubits, acoplamentos ou ruído."
        )
        self.btn_try.clicked.connect(
            lambda: self.example_requested.emit(self.current_example_id)
            if self.current_example_id
            else None
        )
        actions_bar.addWidget(self.btn_run_now)
        actions_bar.addWidget(self.btn_try)
        card.body().addLayout(actions_bar)

        # Prévia do circuito de preparação inicial
        prep_caption = QLabel("CIRCUITO DE PREPARAÇÃO DO ESTADO INICIAL")
        prep_caption.setObjectName("Eyebrow")
        card.add(prep_caption)
        self.preparation = PreparationPreview()
        card.add(self.preparation)

        # Grade 2x2 de fichas explicativas (Física, Resultados Esperados, Bloch 3D e O que Variar)
        self.cards_grid = QGridLayout()
        self.cards_grid.setHorizontalSpacing(12)
        self.cards_grid.setVerticalSpacing(12)

        box_phys, self.physics_body = _info_section("Fundamento Físico", "Como a simulação funciona")
        box_res, self.results_body = _info_section("Previsão Quantitativa", "Resultados e métricas esperadas")
        box_bloch, self.bloch_body = _info_section("Visualização 3D", "O que observar na Esfera de Bloch")
        box_tip, self.tip_body = _info_section("Próximo Passo", "O que experimentar alterar")

        self._section_boxes = (box_phys, box_res, box_bloch, box_tip)
        self.cards_grid.addWidget(box_phys, 0, 0)
        self.cards_grid.addWidget(box_res, 0, 1)
        self.cards_grid.addWidget(box_bloch, 1, 0)
        self.cards_grid.addWidget(box_tip, 1, 1)
        card.body().addLayout(self.cards_grid)
        card.body().addStretch(1)

        detail = QScrollArea()
        detail.setWidgetResizable(True)
        detail.setFrameShape(QFrame.NoFrame)
        detail.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        detail.setWidget(card)
        self.splitter.addWidget(detail)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([330, 880])
        self.body().addWidget(self.splitter, 1)

        self.btn_tutorial = SecondaryButton("Aprender fazendo: tutorial interativo de Bell")
        self.btn_tutorial.clicked.connect(self.tutorial_requested.emit)
        self.add_action(self.btn_tutorial)

        self.search.textChanged.connect(self._filter)
        self.level_filter.currentTextChanged.connect(self._filter)
        self.list.currentItemChanged.connect(self._selected)
        self._filter()

    def _set_tags(self, tags: list[str]):
        while self.tags_flow.count():
            item = self.tags_flow.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()
        for text in tags:
            pill = QLabel(text)
            pill.setObjectName("TagPill")
            self.tags_flow.addWidget(pill)

    def _filter(self, *_):
        query = normalized(self.search.text())
        level = self.level_filter.currentText()
        self.list.clear()
        for example in EXAMPLES:
            haystack = normalized(
                " ".join(
                    (
                        example.title,
                        example.description,
                        example.objective,
                        example.expected,
                        example.physics_explanation,
                        example.results_breakdown,
                    )
                )
            )
            if (level == "Todos os níveis" or example.level == level) and all(
                word in haystack for word in query.split()
            ):
                cfg = example.config
                qubits_txt = f"{cfg.system.num_qubits} qubit" + ("s" if cfg.system.num_qubits != 1 else "")
                regime = f"Ruído {cfg.noise.kind}" if cfg.noise.enabled else "Ideal"
                item = QListWidgetItem(f"{example.title}\n{example.level} · {qubits_txt} · {regime}")
                item.setData(Qt.UserRole, example.id)
                self.list.addItem(item)
        if self.list.count():
            self.list.setCurrentRow(0)
        else:
            self.current_example_id = None
            self.title_label.setText("Nenhum experimento encontrado")
            self._set_tags([])
            self.details.setText("Nenhum exemplo corresponde ao filtro atual. Limpe a busca ou troque o nível.")
            self.physics_body.setText("—")
            self.results_body.setText("—")
            self.bloch_body.setText("—")
            self.tip_body.setText("—")
            self.btn_try.setEnabled(False)
            self.btn_run_now.setEnabled(False)

    def _selected(self, item, *_):
        if item is None:
            return
        example = get_example(item.data(Qt.UserRole))
        self.current_example_id = example.id
        self.btn_try.setEnabled(True)
        self.btn_run_now.setEnabled(True)
        cfg = example.config
        n_q = cfg.system.num_qubits
        qubit_label = f"{n_q} qubit" + ("s" if n_q != 1 else "")
        noise_label = (
            f"Ruído {cfg.noise.kind} (p1={cfg.noise.p1:g}, p2={cfg.noise.p2:g})"
            if (cfg.noise.enabled and cfg.noise.kind == "Despolarizador")
            else f"Ruído Térmico (T₁={cfg.noise.t1_us:g} µs, T₂={cfg.noise.t2_us:g} µs)"
            if cfg.noise.enabled
            else "Evolução Ideal (sem ruído)"
        )
        self.title_label.setText(example.title)
        self._set_tags(
            [
                example.level,
                qubit_label,
                f"Hamiltoniano {cfg.system.hamiltonian} (J={cfg.system.J:g}, h={cfg.system.h:g})",
                noise_label,
                f"{cfg.shots} shots",
            ]
        )
        self.preparation.set_preparation(cfg.system.num_qubits, cfg.system.initial_state)
        self.details.setText(f"{example.description}  Objetivo: {example.objective}")
        self.physics_body.setText(example.physics_explanation or example.objective)
        self.results_body.setText(
            (example.results_breakdown + f"\n\nResumo: {example.expected}")
            if example.results_breakdown
            else example.expected
        )
        self.bloch_body.setText(
            example.bloch_behavior
            or "Execute a simulação e percorra os snapshots na Esfera de Bloch 3D para acompanhar a trajetória de cada qubit."
        )
        self.tip_body.setText(
            example.exploration_tip
            or "Abra uma cópia editável para variar acoplamentos, passos Trotter e intensidade do ruído."
        )

    def select_example(self, identifier):
        get_example(identifier)
        self.search.clear()
        self.level_filter.setCurrentIndex(0)
        for row in range(self.list.count()):
            if self.list.item(row).data(Qt.UserRole) == identifier:
                self.list.setCurrentRow(row)

    def _reflow_cards(self):
        if not hasattr(self, "_section_boxes"):
            return
        single_col = self.width() < 1060 * max(1.0, self.font().pixelSize() / 15.0)
        for box in self._section_boxes:
            self.cards_grid.removeWidget(box)
        if single_col:
            for idx, box in enumerate(self._section_boxes):
                self.cards_grid.addWidget(box, idx, 0)
            self.cards_grid.setColumnStretch(0, 1)
            self.cards_grid.setColumnStretch(1, 0)
        else:
            for idx, box in enumerate(self._section_boxes):
                self.cards_grid.addWidget(box, idx // 2, idx % 2)
            self.cards_grid.setColumnStretch(0, 1)
            self.cards_grid.setColumnStretch(1, 1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "splitter"):
            self.splitter.setOrientation(
                Qt.Vertical
                if self.width() < 850 * max(1, self.font().pixelSize() / 15)
                else Qt.Horizontal
            )
        self._reflow_cards()
