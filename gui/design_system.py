"""Superfícies e hierarquia do estúdio científico, sem estado de experimento."""
from dataclasses import dataclass
from pathlib import Path
from PySide6.QtWidgets import QApplication, QFrame, QVBoxLayout, QLabel


@dataclass(frozen=True)
class LayoutTokens:
    page_margin: int = 22
    section_gap: int = 16
    control_gap: int = 8
    panel_padding: int = 16
    inspector_width: int = 380
    handle_width: int = 4


LAYOUT = LayoutTokens()


class Surface(QFrame):
    """Uma superfície de trabalho; não cria caixas para cada campo."""
    def __init__(self, title=None, description=None, *, role='StudioPanel', parent=None):
        super().__init__(parent)
        self.setObjectName(role)
        self._body = QVBoxLayout(self)
        self._body.setContentsMargins(LAYOUT.panel_padding, LAYOUT.section_gap,
                                      LAYOUT.panel_padding, LAYOUT.section_gap)
        self._body.setSpacing(LAYOUT.control_gap)
        if title:
            heading = QLabel(title)
            heading.setObjectName('PanelTitle')
            heading.setWordWrap(True)
            self._body.addWidget(heading)
        if description:
            hint = QLabel(description)
            hint.setObjectName('FieldHint')
            hint.setWordWrap(True)
            self._body.addWidget(hint)

    def body(self):
        return self._body

    def add(self, widget, stretch=0):
        self._body.addWidget(widget, stretch)
        return widget


def studio_qss(p):
    """Hierarquia de plataforma: cabeçalho, navegação lateral, comandos, painéis e dados."""
    app = QApplication.instance()
    activity_padding = 10 if app and int(app.property('entrelaFontSize') or 15) >= 20 else 18
    chrome_bg = p.chrome_bg or p.bg
    chrome_border = p.chrome_border or p.border
    chrome_text = p.chrome_text or p.text
    chrome_muted = p.chrome_muted or p.text_muted
    chrome_hover = p.chrome_hover or p.surface
    chrome_selected = p.chrome_selected or p.primary_muted
    chrome_accent = p.chrome_accent or p.primary
    icons = (Path(__file__).resolve().parent / 'assets' / 'icons').as_posix()
    check_icon = "check-light.svg" if p.primary_on.lower() == "#ffffff" else "check.svg"
    return f'''
QFrame#GlobalHeader {{ background: {p.bg}; border: none; border-bottom: 1px solid {p.border}; }}
QLabel#GlobalBrand {{ color: {p.text}; font-size: 18px; font-weight: 600; }}
QLabel#GlobalProduct {{ color: {p.text_dim}; font-size: 12px; border-left: 1px solid {p.border}; padding-left: 14px; }}
QLabel#BackendBadge {{ color: {p.primary}; background: {p.primary_muted}; padding: 4px 8px; border-radius: 6px; font-size: 11px; }}
QPushButton#GlobalAction {{ background: transparent; color: {p.text}; border: 1px solid transparent; border-radius: 7px; padding: 6px 10px; }}
QPushButton#GlobalAction:hover {{ background: {p.surface}; border-color: {p.border}; }}
QPushButton#GlobalAction:focus {{ border: 2px solid {p.primary}; }}
QFrame#ScaleControl {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 7px; }}
QToolButton#ScaleStepButton {{ background: transparent; color: {p.text}; border: none; border-radius: 5px; padding: 3px 7px; font-weight: 600; min-width: 22px; min-height: 24px; }}
QToolButton#ScaleStepButton:hover {{ background: {p.surface_hover}; color: {p.primary}; }}
QPushButton#ScaleResetButton {{ background: transparent; color: {p.text_muted}; border: none; padding: 3px 6px; font-size: 12px; min-height: 22px; }}
QPushButton#ScaleResetButton:hover {{ color: {p.text}; background: {p.surface}; }}

QFrame#PageHeader {{ background: {p.bg}; border-bottom: 1px solid {p.border}; }}
QLabel#TopbarTitle {{ font-size: 21px; font-weight: 600; color: {p.text}; }}
QLabel#TopbarBreadcrumb {{ font-size: 12px; color: {p.text_dim}; }}
QWidget#PageSurface {{ background: {p.bg}; }}
QFrame#StudioPanel, QWidget#InspectorPanel, QFrame#EvidencePanel {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 10px; }}
QFrame#TelemetryCard {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 10px; }}
QFrame#QubitLiveCard {{ background: {p.surface}; border: 1px solid {p.border}; border-left: 3px solid {p.primary}; border-radius: 8px; }}
QFrame#HelpCard {{ background: {p.bg_elevated}; border: 1px solid {p.border_strong}; border-radius: 10px; }}
QFrame#HelpFormulaBox {{ background: {p.surface}; border: 1px solid {p.border}; border-left: 3px solid {p.primary}; border-radius: 6px; }}
QFrame#ActiveRunBanner {{ background: {p.primary_faint}; border: 1px solid {p.primary_muted}; border-left: 3px solid {p.primary}; border-radius: 8px; }}
QFrame#LinkedViewsBar {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 9px; }}
QFrame#ExampleSectionCard {{ background: {p.surface}; border: 1px solid {p.border}; border-radius: 8px; }}
QLabel#TagPill {{ background: {p.primary_muted}; color: {p.primary}; border: 1px solid {p.border}; border-radius: 6px; padding: 3px 8px; font-size: 11px; font-weight: 600; }}
QLabel#NavBadge {{ background: {p.action_bg}; color: {p.action_on}; border-radius: 8px; padding: 1px 7px; font-size: 11px; font-weight: 600; }}

QFrame#DocumentHeader {{ background: transparent; border: none; }}
QLineEdit#DocumentTitle {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 8px; color: {p.text}; font-size: 16px; font-weight: 500; padding: 7px 12px; }}
QLineEdit#DocumentTitle:hover {{ border-color: {p.border_strong}; }}
QLineEdit#DocumentTitle:focus {{ background: {p.surface}; border: 2px solid {p.primary}; padding: 6px 11px; }}
QLabel#Eyebrow {{ color: {p.text_muted}; font-size: 11px; font-weight: 600; letter-spacing: 0.6px; }}
QLabel#PanelTitle {{ color: {p.text}; font-size: 15px; font-weight: 600; }}
QLabel#ContextBadge {{ color: {p.primary}; background: {p.primary_faint}; border: 1px solid {p.border}; padding: 3px 9px; border-radius: 6px; font-size: 11px; font-weight: 600; }}
QLabel#MetricCompact {{ color: {p.text}; font-size: 19px; font-weight: 600; }}
QFrame#Card {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 10px; }}
QFrame#MetricTile {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-left: 3px solid {p.primary}; border-radius: 8px; }}
QFrame#SectionCard {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 9px; }}
QFrame#ExecutionBar, QFrame#TransportBar, QFrame#CommandBar {{ background: {p.bg_elevated}; border: none; border-top: 1px solid {p.border}; border-radius: 0; }}

/* ============ SIDEBAR LATERAL OTIMIZADA ============ */
QFrame#Sidebar {{ background: {chrome_bg}; border-right: 1px solid {chrome_border}; }}
QLabel#SidebarLogo {{ color: {chrome_text}; }}
QFrame#Sidebar QLabel#Eyebrow, QFrame#Sidebar QLabel#FieldHint {{ color: {chrome_muted}; }}
QFrame#ActiveRunBanner QLabel#Eyebrow, QFrame#ActiveRunBanner QLabel#FieldHint {{ color: {p.text_muted}; }}
QFrame#Sidebar QLabel#ExecutionIdentity {{ color: {p.text}; }}
QPushButton#NavButton {{ color: {chrome_muted}; background: transparent; border: 1px solid transparent; border-left: 3px solid transparent; border-radius: 7px; padding: 7px 12px; font-weight: 500; text-align: left; }}
QPushButton#NavButton:checked {{ background: {chrome_selected}; border-color: {chrome_border}; border-left: 3px solid {chrome_accent}; color: {chrome_accent}; font-weight: 600; }}
QPushButton#NavButton:hover {{ background: {chrome_hover}; color: {chrome_text}; }}
QPushButton#NavButton[hasUpdate="true"] {{ color: {chrome_accent}; font-weight: 600; }}
QPushButton#NavButton[hasBadge="true"] {{ padding-right: 68px; }}
QPushButton#NavButton[compact="true"] {{ padding: 7px 8px; }}
QPushButton#NavGroup {{ color: {chrome_muted}; font-size: 11px; font-weight: 700; letter-spacing: 0.5px; padding: 10px 10px 4px 10px; border-radius: 6px; text-align: left; }}
QPushButton#NavGroup:hover {{ background: {chrome_hover}; color: {chrome_text}; }}
QToolButton#SidebarToggle {{ background: {chrome_hover}; border: 1px solid {chrome_border}; border-radius: 7px; padding: 5px 8px; color: {chrome_muted}; }}
QToolButton#SidebarToggle:hover {{ background: {chrome_selected}; color: {chrome_text}; border-color: {chrome_border}; }}
QPushButton#NavGroup[activeGroup="true"] {{ color: {chrome_accent}; }}

QPushButton#ConfigStep {{ background: transparent; border: 1px solid transparent; border-left: 3px solid transparent; border-radius: 7px; text-align: left; padding: 7px 10px; }}
QPushButton#ConfigStep:checked {{ background: {p.primary_faint}; border-color: {p.border}; border-left-color: {p.primary}; color: {p.primary}; font-weight: 600; }}
QPushButton, QToolButton {{ border-radius: 7px; }}
QPushButton#PrimaryButton {{ color: {p.action_on}; background: {p.action_bg}; border: 1px solid {p.action_bg}; border-radius: 8px; padding: 9px 18px; font-weight: 600; }}
QPushButton#PrimaryButton:hover {{ color: {p.action_on}; background: {p.action_hover}; border-color: {p.action_hover}; }}
QPushButton#PrimaryButton:pressed {{ color: {p.action_on}; background: {p.action_pressed}; border-color: {p.action_pressed}; }}
QPushButton#PrimaryButton:disabled {{ background: {p.surface}; color: {p.text_dim}; border-color: {p.border}; }}
QPushButton#GhostButton {{ background: transparent; color: {p.primary}; border: 1px solid transparent; border-radius: 7px; padding: 6px 10px; }}
QPushButton#GhostButton:hover {{ background: {p.surface}; color: {p.text}; border-color: {p.border}; }}

QPushButton[gateFamily] {{ background: {p.surface}; color: {p.text}; border: 1px solid {p.border}; border-left: 3px solid {p.primary}; border-radius: 8px; font-weight: 500; padding: 6px 8px; }}
QPushButton[gateFamily="phase"] {{ border-left-color: {p.q2}; }}
QPushButton[gateFamily="controlled"] {{ border-left-color: {p.q3}; }}
QPushButton[gateFamily="rotation"] {{ border-left-color: {p.q4}; }}
QPushButton[gateFamily]:hover {{ background: {p.surface_hover}; border-color: {p.primary}; }}
QPushButton[gateFamily]:disabled {{ background: {p.bg_elevated}; color: {p.text_dim}; border-color: {p.border}; }}

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{ background: {p.surface}; color: {p.text}; border: 1px solid {p.border_strong}; border-radius: 7px; selection-background-color: {p.primary_muted}; padding: 7px 10px; }}
QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{ background: {p.surface_hover}; border-color: {p.primary}; }}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border: 2px solid {p.primary}; }}

QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {p.border_strong}; border-radius: 4px; background-color: {p.surface}; }}
QCheckBox::indicator:hover {{ border-color: {p.primary}; }}
QCheckBox::indicator:checked {{ background-color: {p.primary}; border-color: {p.primary}; image: url("{icons}/{check_icon}"); }}

/* ============ ABAS E BOTÕES DE ROLAGEM (CORRIGE BOTÕES ANTERIOR/PRÓXIMO VAZIOS) ============ */
QTabWidget::pane {{ border: none; background: transparent; }}
QTabBar::tab {{ color: {p.text_muted}; background: {p.bg_elevated}; border: none; border-top: 2px solid transparent; border-bottom: 1px solid {p.border}; border-radius: 0; padding: 9px 15px; }}
QTabBar::tab:hover {{ color: {p.text}; background: {p.surface}; }}
QTabBar::tab:selected {{ color: {p.text}; font-weight: 600; border-top: 2px solid transparent; border-bottom: 2px solid {p.primary}; background: {p.surface}; }}
QTabBar::scroller {{ width: 52px; }}
QTabBar QToolButton {{ background: {p.surface}; color: {p.text}; border: 1px solid {p.border_strong}; border-radius: 5px; padding: 2px; margin: 2px 1px; min-width: 22px; min-height: 22px; }}
QTabBar QToolButton:hover {{ background: {p.surface_hover}; border-color: {p.primary}; }}
QTabBar QToolButton:disabled {{ background: {p.bg_elevated}; border-color: {p.border}; }}
QTabBar QToolButton::left-arrow {{ image: url("{icons}/chevron-left.svg"); width: 12px; height: 12px; }}
QTabBar QToolButton::right-arrow {{ image: url("{icons}/chevron-right.svg"); width: 12px; height: 12px; }}
QTabBar#ViewTabs::tab {{ padding: 8px 12px; border-radius: 0; }}
QTabBar#ViewTabs::tab:selected {{ background: {p.surface}; color: {p.text}; }}

/* ============ LISTAS E TABELAS (SEM ITENS QUEBRADOS) ============ */
QListWidget {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 8px; padding: 4px; outline: none; }}
QListWidget::item {{ padding: 8px 10px; margin: 1px 0; border-radius: 6px; border-left: 3px solid transparent; color: {p.text}; }}
QListWidget::item:hover {{ background: {p.surface}; }}
QListWidget::item:selected {{ background: {p.primary_muted}; color: {p.text}; border-left: 3px solid {p.primary}; font-weight: 600; }}

QTableView, QTreeView {{ background: {p.bg_elevated}; alternate-background-color: {p.bg}; border: 1px solid {p.border}; border-radius: 8px; gridline-color: {p.border}; selection-background-color: {p.primary_muted}; selection-color: {p.text}; }}
QHeaderView::section {{ background: {p.surface}; color: {p.text}; border: none; border-bottom: 1px solid {p.border_strong}; padding: 9px 12px; font-weight: 600; }}
QTableWidget::item, QTableView::item {{ border-bottom: 1px solid {p.border}; padding: 8px 12px; }}
QTableWidget::item:alternate, QTableView::item:alternate {{ background: {p.bg}; }}
QTableWidget::item:selected, QTableView::item:selected {{ background: {p.primary_muted}; color: {p.text}; }}

QSplitter::handle {{ background: {p.border}; }}
QSplitter::handle:horizontal {{ width: 3px; margin: 0 2px; }}
QSplitter::handle:vertical {{ height: 3px; margin: 2px 0; }}
QSplitter::handle:hover {{ background: {p.primary}; }}

QListWidget#PreferenceCategories {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 8px; }}
QListWidget#PreferenceCategories::item {{ padding: 10px 12px; margin: 1px 0; border-radius: 6px; border-left: 3px solid transparent; }}
QListWidget#PreferenceCategories::item:selected {{ background: {p.primary_muted}; color: {p.text}; border-left-color: {p.primary}; font-weight: 600; }}

QPushButton:focus, QToolButton:focus, QTableView:focus, QListView:focus {{ border: 2px solid {p.primary}; }}
QPushButton#PrimaryButton:focus {{ border: 2px solid {p.text}; }}

QPushButton#GlobalDestination {{ background: transparent; border: none; border-bottom: 3px solid transparent; padding: 10px 14px; color: {p.text_muted}; border-radius: 0; }}
QPushButton#GlobalDestination:checked {{ color: {p.text}; border-bottom-color: {p.primary}; font-weight: 600; }}
QPushButton#GlobalDestination:hover {{ background: {p.surface}; color: {p.text}; }}
QPushButton#GlobalDestination:focus {{ border: 2px solid {p.primary}; }}
QTabBar#ActivityTabs::tab {{ border: 1px solid {p.border_strong}; border-radius: 8px; padding: 7px {activity_padding}px; margin-right: 6px; background: {p.bg_elevated}; }}
QTabBar#ActivityTabs::tab:selected {{ background: {p.action_bg}; color: {p.action_on}; border-color: {p.action_bg}; font-weight: 600; }}
QTabBar#ObservationTabs::tab, QTabBar#ProjectTabs::tab {{ background: transparent; border-top: none; border-bottom: 2px solid transparent; padding: 8px 14px; }}
QTabBar#ObservationTabs::tab:selected, QTabBar#ProjectTabs::tab:selected {{ border-bottom-color: {p.primary}; color: {p.text}; background: {p.surface}; }}
QFrame#ProjectCard {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 10px; }}
QLabel#ExecutionIdentity {{ color: {p.text}; font-weight: 600; }}
QPushButton#Breadcrumb {{ color: {p.primary}; background: transparent; border: 1px solid transparent; padding: 2px 5px; text-align: left; min-height: 22px; }}
QPushButton#Breadcrumb:focus {{ border: 2px solid {p.primary}; }}
QPushButton#Breadcrumb:hover {{ text-decoration: underline; background: {p.surface}; border-radius: 4px; }}
QPushButton#ConfigStep[invalid="true"] {{ color: {p.danger}; border-left-color: {p.danger}; }}
QWidget#PreparationSteps {{ background: {p.bg_elevated}; border: 1px solid {p.border}; border-radius: 10px; }}
'''
