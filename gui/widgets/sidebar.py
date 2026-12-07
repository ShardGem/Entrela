"""Navegação lateral otimizada com grupos independentes, vínculo de execução ativa e badges."""
from PySide6.QtCore import Qt, Signal, QSize, QPropertyAnimation, QEasingCurve, QEvent, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QToolButton,
    QLabel,
    QScrollArea,
)
from gui.icons import get_icon
from gui.theme import PALETTE
from gui.branding import application_icon
from gui.navigation import NAV_ITEMS, NAV_GROUPS, NAV_ACTIONS
from gui.formatting import metric_display, percentage_display


class NavButton(QPushButton):
    def __init__(self, icon_name, label, parent=None):
        super().__init__(parent)
        self.icon_name = icon_name
        self.label = label
        self.setObjectName('NavButton')
        self.setCheckable(True)
        self.setAutoExclusive(False)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(40)
        self.setAccessibleName(label)
        self.setToolTip(label)
        self.setText('  ' + label)

        # Badge filho transparente a cliques (não altera self.text()!).
        overlay = QHBoxLayout(self)
        overlay.setContentsMargins(6, 0, 8, 0)
        overlay.addStretch(1)
        self.badge = QLabel()
        self.badge.setObjectName('NavBadge')
        self.badge.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.badge.hide()
        overlay.addWidget(self.badge, 0, Qt.AlignRight | Qt.AlignVCenter)

        self._refresh_icon()

    def set_badge(self, text: str = "", *, highlight: bool = False):
        has_text = bool(text and text.strip())
        self.badge.setText(text.strip())
        self.badge.setVisible(has_text)
        self.setProperty("hasBadge", has_text)
        self.setProperty("hasUpdate", bool(highlight and has_text))
        self.style().unpolish(self)
        self.style().polish(self)
        self._refresh_icon()

    def _refresh_icon(self):
        active_or_updated = self.isChecked() or bool(self.property("hasUpdate"))
        active = PALETTE.chrome_accent or PALETTE.primary
        muted = PALETTE.chrome_muted or PALETTE.text_muted
        self.setIcon(get_icon(self.icon_name, active if active_or_updated else muted))
        self.setIconSize(QSize(20, 20))

    def setChecked(self, checked):
        super().setChecked(checked)
        self._refresh_icon()


class Sidebar(QFrame):
    navigate = Signal(str)
    compact_requested = Signal(bool)
    ITEMS = NAV_ITEMS
    GROUPS = NAV_GROUPS
    DESCRIPTIONS = {
        'dashboard': 'Retome uma investigação recente, organize projetos ou comece um novo experimento.',
        'simulation': 'Configure qubits, Hamiltoniano, evolução, ruído e shots em uma visão contínua e intuitiva.',
        'circuit': 'Monte circuitos arrastando portas (H, CNOT, Toffoli, RX…) diretamente para qualquer qubit.',
        'results': 'Analise estatísticas, distribuições, interpretação física e dados da execução ativa.',
        'bloch': 'Acompanhe a Esfera de Bloch 3D etapa por etapa com probabilidades, pureza e estado global ao vivo.',
        'analysis': 'Execute estudos e varreduras de ruído, parâmetros e convergência de Trotter.',
        'mitigation': 'Aplique Zero-Noise Extrapolation (ZNE) e avalie erro e incerteza do observável.',
        'comparison': 'Compare duas execuções lado a lado destacando automaticamente o que mudou entre elas.',
        'history': 'Pesquise, inspecione o circuito gráfico e reabra execuções salvas.',
        'library': 'Registre anotações científicas, objetivos, hipóteses e conclusões.',
        'configurations': 'Carregue ou gerencie configurações de parâmetros salvas.',
        'documentation': 'Gere relatórios científicos PDF A4, pacotes ZIP reproduzíveis e figuras.',
        'examples': 'Explore 12 experimentos guiados com explicação física completa e execução em 1 clique.',
        'docs': 'Consulte o guia interativo, fórmulas, conceitos quânticos e referências.',
        'settings': 'Escolha entre 7 temas científicos, ajuste escala (Ctrl+/Ctrl-), acessibilidade e backups.',
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._width_timer = QTimer(self)
        self._width_timer.setSingleShot(True)
        self._width_timer.setInterval(0)
        self._width_timer.timeout.connect(self._fit_width)
        self.setObjectName('Sidebar')
        self.buttons = {}
        self.group_buttons = {}
        self.group_bodies = {}
        self._animations = {}
        self._compact = False
        self._active = 'dashboard'
        self._unseen_updates: set[str] = set()
        self._snapshot_count = 0
        self._expanded_groups = {key for key, _, _, _ in self.GROUPS}
        self._build()
        self.set_compact(False)
        self.set_active('dashboard')

    def _build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(4)

        self.brand_box = QWidget()
        brand = QHBoxLayout(self.brand_box)
        brand.setContentsMargins(8, 2, 8, 4)
        logo = QLabel()
        self.logo = logo
        logo.setPixmap(application_icon().pixmap(26, 26))
        logo.setFixedSize(28, 28)
        brand.addWidget(logo)
        self.logo_title = QLabel('Entrela')
        self.logo_title.setObjectName('SidebarLogo')
        brand.addWidget(self.logo_title, 1)
        outer.addWidget(self.brand_box)

        navigation = QHBoxLayout()
        navigation.setContentsMargins(8, 2, 4, 4)
        caption = QLabel('NAVEGAÇÃO')
        self.navigation_caption = caption
        caption.setObjectName('Eyebrow')
        navigation.addWidget(caption, 1)
        self.toggle = QToolButton()
        self.toggle.setObjectName('SidebarToggle')
        self.toggle.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.toggle.setCursor(Qt.PointingHandCursor)
        self.toggle.setMinimumHeight(32)
        self.toggle.setIconSize(QSize(18, 18))
        self.toggle.clicked.connect(lambda: self.compact_requested.emit(not self._compact))
        navigation.addWidget(self.toggle)
        outer.addLayout(navigation)

        self.buttons['dashboard'] = self._make_button('dashboard')
        outer.addWidget(self.buttons['dashboard'])

        # Banner de vínculo da execução ativa: conecta visualmente Simulação, Resultados e Bloch 3D
        self.active_run_box = QFrame()
        self.active_run_box.setObjectName('ActiveRunBanner')
        run_layout = QVBoxLayout(self.active_run_box)
        run_layout.setContentsMargins(10, 8, 10, 8)
        run_layout.setSpacing(4)
        self.active_run_eyebrow = QLabel('EXECUÇÃO ATIVA')
        self.active_run_eyebrow.setObjectName('Eyebrow')
        self.active_run_title = QLabel('Nenhuma execução carregada')
        self.active_run_title.setObjectName('ExecutionIdentity')
        self.active_run_title.setWordWrap(True)
        self.active_run_meta = QLabel('')
        self.active_run_meta.setObjectName('FieldHint')
        self.active_run_meta.setWordWrap(True)
        quick_row = QHBoxLayout()
        quick_row.setContentsMargins(0, 2, 0, 0)
        quick_row.setSpacing(6)
        self.quick_results_btn = QPushButton('Estatísticas')
        self.quick_results_btn.setCursor(Qt.PointingHandCursor)
        self.quick_results_btn.setToolTip('Ir direto aos gráficos e métricas desta execução')
        self.quick_results_btn.clicked.connect(lambda: self._on_click('results'))
        self.quick_bloch_btn = QPushButton('Bloch 3D')
        self.quick_bloch_btn.setCursor(Qt.PointingHandCursor)
        self.quick_bloch_btn.setToolTip('Abrir a evolução na Esfera de Bloch 3D desta execução')
        self.quick_bloch_btn.clicked.connect(lambda: self._on_click('bloch'))
        quick_row.addWidget(self.quick_results_btn, 1)
        quick_row.addWidget(self.quick_bloch_btn, 1)
        run_layout.addWidget(self.active_run_eyebrow)
        run_layout.addWidget(self.active_run_title)
        run_layout.addWidget(self.active_run_meta)
        run_layout.addLayout(quick_row)
        self.active_run_box.hide()
        outer.addWidget(self.active_run_box)

        self.scroll = QScrollArea()
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 2, 0)
        layout.setSpacing(4)
        for key, title, icon, items in self.GROUPS:
            header = QPushButton()
            header.setObjectName('NavGroup')
            header.setMinimumHeight(28)
            header.setIconSize(QSize(18, 18))
            header.setCursor(Qt.PointingHandCursor)
            header.setAccessibleName(title + ' — expandir ou recolher grupo')
            header.clicked.connect(lambda checked=False, key=key: self._expand(key))
            layout.addWidget(header)
            self.group_buttons[key] = header
            body = QWidget()
            children = QVBoxLayout(body)
            children.setContentsMargins(6, 0, 0, 2)
            children.setSpacing(2)
            for page in items:
                button = self._make_button(page, title)
                children.addWidget(button)
                self.buttons[page] = button
            self.group_bodies[key] = body
            animation = QPropertyAnimation(body, b'maximumHeight', self)
            animation.setDuration(180)
            animation.setEasingCurve(QEasingCurve.InOutCubic)
            animation.finished.connect(lambda key=key: self._finish_animation(key))
            self._animations[key] = animation
            layout.addWidget(body)
        layout.addStretch()
        self.scroll.setWidget(content)
        outer.addWidget(self.scroll, 1)
        self.buttons['settings'] = self._make_button('settings')
        outer.addWidget(self.buttons['settings'])

    def set_experiment_context(self, experiment, title: str = "", *, newly_computed: bool = False):
        """Exibe vínculo explícito entre a simulação executada e as telas de Resultados/Bloch 3D."""
        if experiment is None:
            self.active_run_box.hide()
            self._unseen_updates.clear()
            self._snapshot_count = 0
            self._sync_badges()
            return

        r = experiment.result
        c = experiment.config
        snapshots = len(r.states or []) or (1 if r.final_state is not None else 0)
        self._snapshot_count = snapshots
        shown_title = (title or "Execução atual").strip()
        self.active_run_title.setText(shown_title)
        fid_txt = f"F {metric_display(r.fidelity, 4)}" if r.fidelity is not None else "Sem F"
        pur_txt = f"Pureza {percentage_display(r.purity, 0)}" if r.purity is not None else ""
        snap_txt = f"{snapshots} etapa{'s' if snapshots != 1 else ''} 3D"
        kind_txt = "Circuito" if c.circuit is not None else c.system.hamiltonian
        meta_parts = [p for p in (kind_txt, fid_txt, pur_txt, snap_txt) if p]
        self.active_run_meta.setText(" · ".join(meta_parts))
        self.active_run_eyebrow.setText("NOVO RESULTADO PRONTO" if newly_computed else "EXECUÇÃO SELECIONADA")
        self.active_run_box.setVisible(not self._compact)

        if newly_computed:
            for target in ("results", "bloch"):
                if target != self._active:
                    self._unseen_updates.add(target)
        self._sync_badges()

    def _sync_badges(self):
        if self._compact:
            for btn in self.buttons.values():
                btn.set_badge("")
            return
        if "results" in self.buttons:
            if "results" in self._unseen_updates:
                self.buttons["results"].set_badge("Novo", highlight=True)
            else:
                self.buttons["results"].set_badge("")
        if "bloch" in self.buttons:
            if "bloch" in self._unseen_updates:
                label = f"Novo · {self._snapshot_count}" if self._snapshot_count else "Novo"
                self.buttons["bloch"].set_badge(label, highlight=True)
            elif self._snapshot_count > 0:
                self.buttons["bloch"].set_badge(f"{self._snapshot_count} 3D", highlight=False)
            else:
                self.buttons["bloch"].set_badge("")

    def _make_button(self, key, group=None):
        label = dict(self.ITEMS)[key]
        icon = {'library': 'annotations'}.get(key, key)
        button = NavButton(icon, label)
        if key in NAV_ACTIONS:
            button.setCheckable(False)
        context = f'{group} · {label}' if group else label
        button.setToolTip(context + '\n' + self.DESCRIPTIONS[key])
        button.setAccessibleDescription(self.DESCRIPTIONS[key])
        button.clicked.connect(lambda checked=False, key=key: self._on_click(key))
        return button

    def _expand(self, key):
        if key in self._expanded_groups:
            self._expanded_groups.remove(key)
        else:
            self._expanded_groups.add(key)
        self._refresh_groups(animate=True)

    def _finish_animation(self, key):
        body = self.group_bodies[key]
        expanded = key in self._expanded_groups
        body.setVisible(expanded)
        body.setMaximumHeight(16777215 if expanded else 0)

    def _refresh_groups(self, animate=False):
        app = QApplication.instance()
        motion = self.isVisible() and not bool(app.property('entrelaReduceMotion') if app else False)
        for key, title, icon, items in self.GROUPS:
            expanded = key in self._expanded_groups
            body = self.group_bodies[key]
            animation = self._animations[key]
            current = body.height() if body.isVisible() else 0
            changed = bool(body.property('expanded')) != expanded
            animation.stop()
            body.setProperty('expanded', expanded)
            if animate and changed and motion:
                body.setVisible(True)
                body.setMaximumHeight(current)
                animation.setStartValue(current)
                animation.setEndValue(body.sizeHint().height() if expanded else 0)
                animation.start()
            else:
                self._finish_animation(key)
            button = self.group_buttons[key]
            button.setText(title)
            button.setCheckable(True)
            button.setChecked(expanded)
            button.setToolTip(title + (' — recolher grupo' if expanded else ' — expandir grupo') + '\n' + ' · '.join(dict(self.ITEMS)[page] for page in items))
            button.setAccessibleName(title + (' — grupo expandido' if expanded else ' — grupo recolhido'))
            button.setProperty('activeGroup', self._active in items)
            button.setProperty('compact', self._compact)
            button.setProperty('expanded', expanded)
            button.style().unpolish(button)
            button.style().polish(button)
            active = PALETTE.chrome_accent or PALETTE.primary
            muted = PALETTE.chrome_muted or PALETTE.text_muted
            button.setIcon(get_icon('chevron-down' if expanded else 'next', active if self._active in items else muted))
            button.setIconSize(QSize(15, 15))

    def _on_click(self, key):
        if key not in NAV_ACTIONS:
            self.set_active(key)
        self.navigate.emit(key)

    def set_active(self, key):
        self._active = key
        if key in self._unseen_updates:
            self._unseen_updates.discard(key)
        for page, button in self.buttons.items():
            button.setChecked(page == key)
        group = next((name for name, _, _, items in self.GROUPS if key in items), None)
        if group:
            self._expanded_groups.add(group)
        self._refresh_groups()
        self._sync_badges()
        if key in self.buttons:
            if self.scroll.isAncestorOf(self.buttons[key]):
                self.scroll.ensureWidgetVisible(self.buttons[key])

    def set_compact(self, compact):
        self._compact = bool(compact)
        self.logo_title.show()
        self.navigation_caption.setVisible(not compact)
        if hasattr(self, "active_run_box"):
            self.active_run_box.setVisible(not compact and self._snapshot_count > 0)
        self.toggle.setText('Expandir menu' if compact else 'Recolher')
        self.toggle.setIcon(get_icon('expand' if compact else 'collapse', PALETTE.chrome_muted or PALETTE.text_muted))
        self.toggle.setToolTip('Expandir navegação' if compact else 'Recolher navegação')
        self.toggle.setAccessibleName(self.toggle.toolTip())
        for key, label in self.ITEMS:
            button = self.buttons[key]
            button.setText(label)
            button.setProperty('compact', bool(compact))
            button.style().unpolish(button)
            button.style().polish(button)
        for body in self.group_bodies.values():
            body.layout().setContentsMargins(0 if compact else 6, 0, 0, 2)
        self._refresh_groups()
        self._sync_badges()
        self._fit_width()

    def _fit_width(self):
        if self._compact:
            word_width = max(button.fontMetrics().horizontalAdvance(word)
                             for button in self.buttons.values() for word in button.label.split())
            heading_width = max(button.sizeHint().width() for button in self.group_buttons.values())
            width = max(180, word_width + 86, heading_width + 36)
            self.setFixedWidth(width)
            for button in self.buttons.values():
                lines = ['']
                for word in button.label.split():
                    candidate = (lines[-1] + ' ' + word).strip()
                    if lines[-1] and button.fontMetrics().horizontalAdvance(candidate) > width - 86:
                        lines.append(word)
                    else:
                        lines[-1] = candidate
                button.setText('\n'.join(lines))
                button.setMinimumHeight(max(40, len(lines) * button.fontMetrics().height() + 14))
        else:
            for button in self.buttons.values():
                button.setText(button.label)
                button.setMinimumHeight(40)
            text_width = max(button.fontMetrics().horizontalAdvance(button.label) + 60 for button in self.buttons.values())
            self.setFixedWidth(max(276, min(344, text_width + 82)))

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.FontChange, QEvent.StyleChange) and getattr(self, 'group_buttons', None):
            self._width_timer.start()

    def refresh_theme(self):
        if hasattr(self, 'toggle'):
            self.logo.setPixmap(application_icon().pixmap(26, 26))
            self.set_compact(self._compact)
            for button in self.buttons.values():
                button._refresh_icon()
