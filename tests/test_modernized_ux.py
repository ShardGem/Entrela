"""Validação ponta a ponta da modernização de UI/UX, 7 temas, escala Ctrl+/Ctrl-, CNOT/arraste 2D, Bloch ao vivo e ajuda."""

from dataclasses import replace

import pytest

from core.circuit_document import CircuitDocument, CircuitGate
from core.examples import EXAMPLES, create_example_config
from core.simulation import run_experiment
from gui.controllers.appearance import apply_appearance
from gui.palettes import THEMES
from gui.theme import PALETTE
from tests.qt_helpers import wait_until
from tests.test_visual_profiles import _contrast


@pytest.mark.parametrize("theme", tuple(THEMES.keys()))
def test_all_seven_optimized_themes_satisfy_wcag_and_apply_cleanly(window, qt_app, theme):
    apply_appearance(window, theme)
    qt_app.processEvents()
    for text in (PALETTE.text, PALETTE.text_muted, PALETTE.text_dim):
        for surface in (PALETTE.bg, PALETTE.bg_elevated, PALETTE.surface, PALETTE.surface_hover):
            assert _contrast(text, surface) >= 4.5, (theme, text, surface)
    assert _contrast(PALETTE.primary_on, PALETTE.primary) >= 4.5
    assert _contrast(PALETTE.action_on, PALETTE.action_bg) >= 4.5


def test_global_scale_shortcuts_and_topbar_indicator(window, qt_app):
    initial = window.page_settings.font_size.value()
    window.scale_controller.zoom_in()
    qt_app.processEvents()
    assert window.page_settings.font_size.value() == min(24, initial + 1)
    assert f"{window.scale_controller.percentage}%" == window.topbar.scale_label.text()

    window.scale_controller.zoom_out()
    window.scale_controller.zoom_out()
    qt_app.processEvents()
    assert window.page_settings.font_size.value() == max(11, initial - 1)

    window.scale_controller.reset_zoom()
    qt_app.processEvents()
    assert window.page_settings.font_size.value() == window.scale_controller.recommended_font


def test_circuit_editor_cnot_search_multi_qubit_insertion_and_2d_relocation(window, qt_app):
    window.navigation.open_page("circuit")
    editor = window.page_circuit.editor
    editor._new()
    editor.qubits.setValue(3)
    qt_app.processEvents()

    # 1. Busca por CNOT encontra 'cx'
    editor.gate_search.setText("CNOT")
    assert "cx" in editor._visible_gates
    assert "CNOT" in editor.palette_buttons["cx"].text()
    editor.gate_search.clear()

    # 2. Clicar no fio q1 (ou escolher q1) insere porta diretamente em q1, não presa em q0!
    editor._on_wire_clicked(1)
    assert editor.target_qubit.value() == 1
    editor._add("h")
    assert editor.document.gates[0] == CircuitGate("h", (1,))

    # 3. Drag-and-drop de uma porta X diretamente em q2 na posição 0
    editor._drop_gate("x", target_qubit=2, insert_index=0)
    assert editor.document.gates[0] == CircuitGate("x", (2,))
    assert editor.document.gates[1] == CircuitGate("h", (1,))

    # 4. Arraste vertical de uma porta existente (H de q1 para q0) e swap de CNOT
    editor._relocate_gate(source=1, target_col=1, slot=0, new_qubit=0)
    assert editor.document.gates[1] == CircuitGate("h", (0,))

    editor._drop_gate("cx", target_qubit=0, insert_index=2)
    assert editor.document.gates[2] == CircuitGate("cx", (0, 1))
    # Arrastar controle (slot 0) sobre q1 inverte controle e alvo para (1, 0)
    editor._relocate_gate(source=2, target_col=2, slot=0, new_qubit=1)
    assert editor.document.gates[2] == CircuitGate("cx", (1, 0))

    # 5. Edição imediata de qubit no inspetor sem precisar clicar em 'Aplicar alterações'
    editor._select(0)
    editor.qubit_fields[0].setValue(1)
    assert editor.document.gates[0] == CircuitGate("x", (1,))


def test_simulation_links_results_sidebar_badges_and_live_bloch_telemetry(window, qt_app):
    doc = CircuitDocument(2, (CircuitGate("h", (0,)), CircuitGate("cx", (0, 1))))
    base = create_example_config("bell")
    exp = run_experiment(
        replace(
            base,
            circuit=doc,
            shots=64,
            protocol=replace(base.protocol, total_time=2.0, trotter_steps=2),
        )
    )
    window._on_experiment(exp)
    qt_app.processEvents()

    # Concluiu simulação: abriu Resultados, acendeu banner na Sidebar e badge 'Novo · 3' no Bloch 3D
    assert window.is_page_active("results")
    assert not window.sidebar.active_run_box.isHidden()
    assert "Novo" in window.sidebar.buttons["bloch"].badge.text()
    assert "3 etapa" in window.page_results.btn_open_bloch.text()

    # Transição em 1 clique de Resultados para Esfera de Bloch 3D limpa o 'Novo' e exibe telemetria ao vivo
    window.page_results.btn_open_bloch.click()
    qt_app.processEvents()
    assert window.is_page_active("bloch")
    assert "Novo" not in window.sidebar.buttons["bloch"].badge.text()

    bloch = window.page_bloch
    assert bloch.state_labels_check.isChecked()
    assert any("|0⟩" in art.get_text() for art in bloch.canvas._state_label_artists)
    assert any("|1⟩" in art.get_text() for art in bloch.canvas._state_label_artists)

    # Passo 0 (|00⟩) -> Passo 1 (após H em q0) -> Passo 2 (após CNOT: par emaranhado!)
    bloch.slider.setValue(1)
    qt_app.processEvents()
    assert "H" in bloch.live_operation_label.text()
    assert "50.0%" in bloch._live_qubit_cards[0][1].text()

    bloch.slider.setValue(2)
    qt_app.processEvents()
    assert "CNOT" in bloch.live_operation_label.text()
    assert "Emaranhamento" in bloch.live_global_summary.text()
    assert "Pureza local: 50.0%" in bloch._live_qubit_cards[0][1].text()
    assert "Pureza local: 50.0%" in bloch._live_qubit_cards[1][1].text()


def test_contextual_help_and_rich_examples_gallery(window, qt_app):
    # Ajuda contextual abre ficha específica sem textão único
    window._show_help("T₂")
    qt_app.processEvents()
    assert window.help_dock.isVisible()
    assert "T₂" in window.contextual_help.title_label.text()
    assert "2 T₁" in window.contextual_help.formula_label.text()

    # Todos os 12 exemplos têm explicação física, resultados esperados e guia do Bloch 3D
    for ex in EXAMPLES:
        assert len(ex.physics_explanation) > 40
        assert len(ex.results_breakdown) > 40
        assert len(ex.bloch_behavior) > 40

    window.navigation.open_page("examples")
    qt_app.processEvents()
    window.page_examples.select_example("first-qubit")
    window.page_examples.btn_run_now.click()
    wait_until(lambda: window._current_worker is None)
    assert window._current_experiment is not None
    assert window.is_page_active("results")
