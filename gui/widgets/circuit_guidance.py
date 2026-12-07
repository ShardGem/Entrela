"""Plain-language labels, universal quantum gate aliases and learning circuits for the editor."""
from dataclasses import dataclass

from core.learning import CONCEPT_BY_KEY


GATE_NAMES = {
    "h": ("H", "Hadamard"),
    "x": ("X · NOT", "Inversão"),
    "y": ("Y", "Pauli Y"),
    "z": ("Z", "Pauli Z"),
    "s": ("S", "Fase de 90°"),
    "sdg": ("S†", "Inversa de S"),
    "t": ("T", "Fase de 45°"),
    "tdg": ("T†", "Inversa de T"),
    "sx": ("√X", "Raiz de X"),
    "id": ("I", "Identidade"),
    "rx": ("RX", "Rotação em X"),
    "ry": ("RY", "Rotação em Y"),
    "rz": ("RZ", "Rotação em Z"),
    "p": ("P", "Fase relativa"),
    "u": ("U", "Rotação geral"),
    "cx": ("CNOT · CX", "X controlado"),
    "cy": ("CY", "Y controlado"),
    "cz": ("CZ", "Z controlado"),
    "ch": ("CH", "H controlado"),
    "swap": ("SWAP", "Trocar estados"),
    "rxx": ("RXX", "Rotação conjunta XX"),
    "ryy": ("RYY", "Rotação conjunta YY"),
    "rzz": ("RZZ", "Rotação conjunta ZZ"),
    "ccx": ("CCX", "Toffoli · CCNOT"),
}

# Termos adicionais para busca intuitiva sem interferir em filtros exatos (ex.: 'rotacao em x').
GATE_ALIASES = {
    "h": "superposicao walsh",
    "x": "not pauli-x bitflip bit-flip inversora",
    "y": "pauli-y",
    "z": "pauli-z phaseflip phase-flip",
    "id": "idle espera noop",
    "p": "phase u1",
    "u": "u3 euler",
    "cx": "cnot controlled-not not controlado emaranhamento bell",
    "cz": "controlled-z fase controlada",
    "swap": "permutar fios",
    "ccx": "toffoli ccnot and controlado",
}

ANGLE_HELP = "Ângulo em radianos. pi/2 = 90°; pi = 180°; -pi/4 = −45°. Também aceita decimais, como 0,5."
PHASE_HELP = "Fase global em radianos: multiplica o estado inteiro pela mesma fase e não altera probabilidades de medição. Pode permanecer em 0."


@dataclass(frozen=True)
class CircuitTemplate:
    key: str
    title: str
    instruction: str
    prediction: str

    @property
    def document(self):
        return CONCEPT_BY_KEY[self.key].demonstration


TEMPLATES = (
    CircuitTemplate("superposicao", "Criar superposição", "1 qubit · H em q0.", "Ideal em Z: 0 e 1 com 50% cada."),
    CircuitTemplate("bell", "Criar um par de Bell (H + CNOT)", "2 qubits · H em q0; depois CNOT (CX) com controle q0 e alvo q1.", "Ideal em Z: 00 e 11 com 50% cada."),
    CircuitTemplate("qubit", "Inverter um qubit (NOT)", "1 qubit · X (NOT) em q0 troca |0⟩ por |1⟩.", "Ideal em Z: resultado 1 com 100%."),
    CircuitTemplate("interferencia", "Observar interferência", "1 qubit · H, depois Z, depois H em q0.", "Ideal em Z: resultado 1 com 100%."),
    CircuitTemplate("bloch", "Girar o estado na esfera", "1 qubit · H e depois RZ(pi/2) em q0.", "Ideal: vetor de Bloch em +Y; 0 e 1 com 50% cada em Z."),
)

QUICK_START = (
    "Leia o circuito da esquerda para a direita. Cada linha é um qubit (q0, q1, …) iniciando em |0⟩, e cada bloco é uma porta.\n\n"
    "Como inserir portas em qualquer qubit:\n"
    "• Arraste qualquer porta da paleta e solte diretamente sobre a linha do qubit desejado (q0, q1, q2…);\n"
    "• Ou clique em uma linha q0/q1 no desenho (ou ajuste 'Inserir em q…') para definir o qubit alvo e clique na porta;\n"
    "• Você também pode arrastar uma porta já inserida para cima/baixo para trocá-la de qubit, ou para os lados para reordenar!\n\n"
    "Para criar um par de Bell: com 2 qubits, coloque H em q0 e CNOT (CX) com controle q0 e alvo q1 — ou escolha 'Criar um par de Bell' em Modelos prontos.\n\n"
    "As medições finais são feitas na base Z. Nos bitstrings dos resultados, q0 fica à direita (ex.: em '01', q1=0 e q0=1)."
)
