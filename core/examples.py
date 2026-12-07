"""Immutable educational presets with complete physical and expected-results guides."""
from dataclasses import dataclass, replace
from core.types import SystemConfig, SimulationProtocol, NoiseConfig, ExperimentConfig


@dataclass(frozen=True)
class ExampleDefinition:
    id: str
    title: str
    description: str
    objective: str
    expected: str
    level: str
    config: ExperimentConfig
    physics_explanation: str = ""
    results_breakdown: str = ""
    bloch_behavior: str = ""
    exploration_tip: str = ""

    def create_config(self):
        return replace(
            self.config,
            system=replace(self.config.system),
            protocol=replace(self.config.protocol),
            noise=replace(self.config.noise),
        )


def preset(
    qubits=2,
    ham="Ising",
    J=1.0,
    h=0.5,
    state="zero",
    noise=False,
    kind="Despolarizador",
    **parameters,
):
    cfg = ExperimentConfig(
        SystemConfig(qubits, ham, J, h, False, state),
        SimulationProtocol(),
        NoiseConfig(enabled=noise, kind=kind, **parameters),
        shots=4096,
        seed=42,
    )
    cfg.validate()
    return cfg


EXAMPLES = (
    ExampleDefinition(
        "first-qubit",
        "Primeiro qubit · Superposição |+⟩",
        "Superposição equilibrada criada por uma porta Hadamard e leitura na base Z.",
        "Preparar o estado coerente |+⟩ = (|0⟩ + |1⟩)/√2 em um único qubit sob Hamiltoniano nulo.",
        "Fidelidade = 1,0000 (100%); Pureza = 1,0000; medições 0 e 1 próximas de 50% cada (~2048 contagens).",
        "Iniciante",
        preset(1, J=0, h=0, state="plus"),
        physics_explanation=(
            "A preparação aplica uma porta Hadamard sobre |0⟩, criando a superposição coerente |+⟩ = (|0⟩ + |1⟩)/√2 com fase relativa nula. "
            "Como J = 0 e h = 0, o Hamiltoniano é identicamente nulo (H = 0) e o estado permanece estacionário ao longo de todos os passos."
        ),
        results_breakdown=(
            "• Histograma em Z: estados '0' e '1' com probabilidade teórica exata de 50,0% cada (pequena variação amostral de ±0,8% em 4096 shots).\n"
            "• Métricas: Fidelidade = 1,0000 (100%), Pureza global = 1,0000 (100%) e Energia ⟨H⟩ = 0,0000."
        ),
        bloch_behavior=(
            "O vetor de Bloch permanece cravado na superfície equatorial em r = (+1, 0, 0), apontando para |+⟩ (+X) com módulo |r| = 1 e pureza local de 100%."
        ),
        exploration_tip=(
            "Experimente ativar o Ruído Térmico ou adicionar um campo h = 0,8 para observar o vetor começar a girar ou encolher."
        ),
    ),
    ExampleDefinition(
        "bell",
        "Estado de Bell · Par Emaranhado |Φ⁺⟩",
        "Preparação H(q0) + CNOT(q0 → q1) gerando correlação quântica máxima em dois qubits.",
        "Criar o par maximamente emaranhado |Φ⁺⟩ = (|00⟩ + |11⟩)/√2 e contrastar pureza global versus pureza local.",
        "Apenas bitstrings 00 e 11 (~50% cada); Pureza global = 1,0000 (100%), mas Pureza local de cada qubit = 0,5000 (50%).",
        "Iniciante",
        preset(J=0, h=0, state="bell"),
        physics_explanation=(
            "Primeiro, H coloca q0 em superposição (|0⟩ + |1⟩)/√2; em seguida, a porta CNOT usa q0 como controle e inverte q1 quando q0 = 1. "
            "O estado resultante (|00⟩ + |11⟩)/√2 não pode ser fatorado como produto de dois qubits independentes: medir um qubit determina instantaneamente o outro."
        ),
        results_breakdown=(
            "• Histograma em Z: somente '00' e '11' aparecem (~50% cada). Os estados '01' e '10' têm probabilidade exata 0%.\n"
            "• Métricas: Fidelidade = 1,0000 (100%), Pureza global = 1,0000 (100%). Na aba 'Estado Global', a Entropia de partição é 1,000 bit e a Negatividade é 0,500."
        ),
        bloch_behavior=(
            "Fenômeno essencial: embora o sistema de 2 qubits seja 100% puro, tanto q0 quanto q1 têm vetor de Bloch NULO r = (0, 0, 0) no centro da esfera (pureza local = 50%), pois toda a informação está nas correlações entre eles!"
        ),
        exploration_tip=(
            "Compare esta execução com o exemplo 'Bell com despolarização' na tela Comparar execuções para ver '01' e '10' surgirem por erro."
        ),
    ),
    ExampleDefinition(
        "spin-oscillation",
        "Oscilação de Rabi de um Spin",
        "Rotação coerente contínua de um qubit a partir de |0⟩ sob campo magnético transversal X.",
        "Acompanhar a precessão induzida por H = 0,5 X e verificar a lei analítica P(1, t) = sin²(0,5 t).",
        "Em T = 1,0: P(1) = sin²(0,5) ≈ 22,98% e P(0) ≈ 77,02%; Fidelidade = 1,0000 e Energia ⟨H⟩ = 0,0000.",
        "Iniciante",
        preset(1, J=0, h=0.5),
        physics_explanation=(
            "Partindo de |0⟩ (autovetor de Z), aplicamos o Hamiltoniano transversal H = h X com h = 0,5. "
            "Como X não comuta com Z, o operador U(t) = exp(−i 0,5 t X) = RX(t) gira continuamente o estado ao redor do eixo X."
        ),
        results_breakdown=(
            "• Histograma final (t = 1,0): P(|0⟩) = cos²(0,5) ≈ 77,02% e P(|1⟩) = sin²(0,5) ≈ 22,98%.\n"
            "• Curva de Evolução: P(|1⟩) cresce suavemente de 0% em t = 0 até ~23% em t = 1. Aumentando o tempo T para π ≈ 3,1416, P(|1⟩) atinge 100%!"
        ),
        bloch_behavior=(
            "Na Esfera de Bloch 3D, clique em Reproduzir: o vetor sai do polo norte |0⟩ (+Z) e gira pelo plano YZ em direção a −Y mantendo comprimento unitário |r| = 1."
        ),
        exploration_tip=(
            "Altere o Tempo total para 3,14 (π) para assistir a uma inversão completa de |0⟩ até o polo sul |1⟩!"
        ),
    ),
    ExampleDefinition(
        "ising",
        "Cadeia de Ising Transversal (4 qubits)",
        "Competição entre acoplamento vizinho ZZ (J = 1,0) e campo magnético transversal X (h = 0,5).",
        "Observar propagação de correlações e geração dinâmica de emaranhamento em uma cadeia aberta de 4 spins.",
        "Fidelidade = 1,0000 (ideal); distribuição dominada por 0000 com excitações simétricas; vetores locais contraem por emaranhamento.",
        "Intermediário",
        preset(4),
        physics_explanation=(
            "O modelo de Ising com campo transversal H = J ∑ ZᵢZᵢ₊₁ + h ∑ Xᵢ é o paradigma clássico de transições de fase quânticas. "
            "Enquanto o termo h Xᵢ tenta inclinar os spins para superposições, o termo J ZᵢZᵢ₊₁ correlaciona spins vizinhos, gerando emaranhamento multipartite."
        ),
        results_breakdown=(
            "• Histograma: dentre os 16 estados possíveis (0000 a 1111), há simetria espacial entre as extremidades da cadeia (ex.: P(0001) = P(1000)).\n"
            "• Energia ⟨H⟩: conservada aproximadamente constante ao longo dos passos Suzuki–Trotter de 2ª ordem."
        ),
        bloch_behavior=(
            "Os 4 qubits inclinam-se no plano YZ e seus vetores locais encolhem gradualmente (|r| < 1), com os spins internos (q1, q2) emaranhando-se mais intensamente que as bordas (q0, q3)."
        ),
        exploration_tip=(
            "Ative 'Condições periódicas' na configuração para fechar o anel e tornar os 4 qubits perfeitamente equivalentes!"
        ),
    ),
    ExampleDefinition(
        "heisenberg",
        "Modelo de Heisenberg Isotrópico (XXX)",
        "Interação simétrica J(XX + YY + ZZ) aplicada ao estado ferromagnético alinhado |000⟩.",
        "Verificar que o estado todos-alinhados |000⟩ é autoestado exato do acoplamento isotrópico de Heisenberg.",
        "100% das medições em 000; Energia ⟨H⟩ = +2,0000; vetores de Bloch imóveis em +Z durante toda a evolução.",
        "Intermediário",
        preset(3, "Heisenberg", h=0),
        physics_explanation=(
            "No Hamiltoniano H = J ∑ (XᵢXᵢ₊₁ + YᵢYᵢ₊₁ + ZᵢZᵢ₊₁) com J = 1 e 3 qubits abertos (2 ligações), os operadores XX + YY realizam trocas de spin (|01⟩ ↔ |10⟩), "
            "mas anulam |00⟩! Portanto, |000⟩ já é autoestado exato de H com autovalor E = +2J = +2,0, acumulando apenas fase global exp(−iEt)."
        ),
        results_breakdown=(
            "• Histograma: 100% das 4096 contagens em '000'.\n"
            "• Métricas: Fidelidade = 1,0000, Pureza = 1,0000 e Energia ⟨H⟩ = +2,0000 cravada em todos os instantes."
        ),
        bloch_behavior=(
            "As três esferas (q0, q1, q2) permanecem estáticas apontando para o polo norte |0⟩ (+Z) com pureza local 100%."
        ),
        exploration_tip=(
            "Para despertar dinâmica de troca de spins, mude o Estado inicial para |+…+⟩ ou abra o Editor de Circuitos e inverta apenas um qubit (|001⟩)!"
        ),
    ),
    ExampleDefinition(
        "xy",
        "Modelo XY · Troca Coerente de Spins",
        "Dinâmica de acoplamento planar J(XX + YY) a partir da superposição uniforme |+++⟩.",
        "Observar defasagem coletiva e redistribuição de correlações entre spins internos e de borda.",
        "Pureza global permanece 100%, enquanto o spin central q1 contrai mais rápido na esfera de Bloch que q0 e q2.",
        "Intermediário",
        preset(3, "XY", h=0, state="plus"),
        physics_explanation=(
            "O Hamiltoniano XY conserva a magnetização total ∑ Zᵢ, mas quando aplicado à superposição |+++⟩ (que mistura setores de 0, 1, 2 e 3 excitações), "
            "induz fases relativas distintas entre os setores, emaranhando fortemente o spin central com suas duas extremidades."
        ),
        results_breakdown=(
            "• Histograma em Z: todas as 8 bitstrings (000 a 111) mantêm probabilidades próximas de 12,5% porque H preserva os pesos de magnetização em Z de |+++⟩!\n"
            "• Energia ⟨H⟩ = +2,0000 (já que ⟨+++|XX|+++⟩ = 1 e ⟨+++|YY|+++⟩ = 0 para cada ligação)."
        ),
        bloch_behavior=(
            "Apesar de o histograma em Z parecer uniforme, a Esfera de Bloch revela a física oculta no plano XY: os vetores saem de +X e contraem em ritmos diferentes para o centro devido ao emaranhamento!"
        ),
        exploration_tip=(
            "Compare lado a lado com o exemplo 'Modelo XXZ' para ver o efeito da anisotropia longitudinal ZZ."
        ),
    ),
    ExampleDefinition(
        "xxz",
        "Modelo XXZ · Cadeia Anisotrópica",
        "Acoplamento planar XX + YY combinado com anisotropia longitudinal 0,5 J ZZ.",
        "Avaliar como o termo 0,5 J ZZ altera a taxa de emaranhamento e a evolução de fase em relação ao modelo XY.",
        "Fidelidade = 1,0000; Energia ⟨H⟩ = +2,0000; contração distinta dos vetores equatoriais em comparação ao modelo XY.",
        "Intermediário",
        preset(3, "XXZ", h=0, state="plus"),
        physics_explanation=(
            "O modelo XXZ interpola entre o modelo planar XY (Δ = 0) e o isotrópico de Heisenberg (Δ = 1), usando aqui Δ = 0,5: "
            "H = J ∑ (XᵢXᵢ₊₁ + YᵢYᵢ₊₁ + 0,5 ZᵢZᵢ₊₁). A interação ZZ adicional penaliza energeticamente configurações paralelas vs. antiparalelas."
        ),
        results_breakdown=(
            "• Métricas ideais: Fidelidade = 1,0000 e Pureza global = 1,0000.\n"
            "• Embora a distribuição na base Z continue equilibrada em torno de 12,5% por estado, as correlações transversais evoluem em frequência diferente do modelo XY."
        ),
        bloch_behavior=(
            "Inspecione os valores de ⟨X⟩ e pureza local de q0, q1 e q2 a cada snapshot: a adição do termo ZZ acelera a contração do vetor equatorial."
        ),
        exploration_tip=(
            "Execute primeiro o exemplo 'Modelo XY' e depois este 'Modelo XXZ', e abra 'Comparar execuções → Bloch' para ver as duas trajetórias 3D sincronizadas!"
        ),
    ),
    ExampleDefinition(
        "depolarizing-bell",
        "Bell com Ruído Despolarizador",
        "Degradação de um par emaranhado por erros despolarizantes em portas de 1q (2%) e 2q (5%).",
        "Quantificar o surgimento de estados espúrios (01 e 10) e a queda de fidelidade e pureza global.",
        "Surgem contagens de erro em 01 e 10 (~2–3% cada); Fidelidade cai para ~0,93 e Pureza global cai abaixo de 1,0.",
        "Intermediário",
        preset(J=0, h=0, state="bell", noise=True, p1=0.02, p2=0.05),
        physics_explanation=(
            "Cada porta nativa da preparação (H em q0 com erro p₁ = 2% e CNOT em q0,q1 com erro p₂ = 5%) sofre ação do canal despolarizador, "
            "misturando o estado ideal |Φ⁺⟩⟨Φ⁺| com o estado maximamente misto I/4."
        ),
        results_breakdown=(
            "• Histograma: além dos picos principais em '00' e '11' (~47% cada), surgem barras de erro em '01' e '10' (~2,5% a 3% cada) que eram proibidas no caso ideal!\n"
            "• Métricas: Fidelidade ≈ 0,93–0,95 e Pureza global ≈ 0,88–0,91 (provando mistura real com o ambiente, não apenas emaranhamento)."
        ),
        bloch_behavior=(
            "Como os estados locais de Bell já têm r = (0,0,0), abra a aba 'Estado Global & Matriz ρ': você verá as coerências fora da diagonal (cantos 00↔11) reduzidas e diagonais internas 01/10 não nulas!"
        ),
        exploration_tip=(
            "Após executar, clique em 'Mitigação ZNE →' nos Resultados para testar a extrapolação de ruído zero sobre este circuito!"
        ),
    ),
    ExampleDefinition(
        "thermal-decoherence",
        "Decoerência Térmica de um Qubit (T₁ e T₂)",
        "Superposição evoluindo sob campo transversal com relaxamento energético T₁ = 70 µs e coerência T₂ = 100 µs.",
        "Observar amortecimento de amplitude e perda de fase atuando nas portas ao longo dos snapshots.",
        "Fidelidade ligeiramente menor que 1 (~0,998); vetor de Bloch contrai sutilmente em relação à referência ideal tracejada.",
        "Intermediário",
        preset(
            1,
            J=0,
            h=0.5,
            state="plus",
            noise=True,
            kind="Termico",
            t1_us=70,
            t2_us=100,
        ),
        physics_explanation=(
            "O canal de relaxamento térmico modela dois processos físicos simultâneos durante o tempo de execução de cada porta (50 ns): "
            "decaimento espontâneo |1⟩ → |0⟩ governado por T₁ = 70 µs e perda de coerência de fase governada por T₂ = 100 µs."
        ),
        results_breakdown=(
            "• Como t_gate = 50 ns é muito menor que T₁ = 70 µs (razão ~7×10⁻⁴ por porta), a perda em poucos passos é sutil (Fidelidade ≈ 0,998 e Pureza ≈ 0,996).\n"
            "• Isso ilustra fielmente o regime de portas rápidas frente ao tempo de coerência."
        ),
        bloch_behavior=(
            "Ative 'Mesmo circuito sem ruído' na Esfera de Bloch: para T₁ menor (ex.: 1 µs), você verá nitidamente o vetor simulado encolher para dentro da esfera e desviar para +Z em relação à seta ideal tracejada!"
        ),
        exploration_tip=(
            "Abra a configuração e reduza T₁ para 0,5 µs e T₂ para 0,5 µs (ou aumente a duração da porta para 5000 ns) para ver uma espiral dramática de decoerência no Bloch 3D!"
        ),
    ),
    ExampleDefinition(
        "noisy-ising",
        "Cadeia de Ising Ruidosa (4 qubits)",
        "Decomposição Suzuki–Trotter de 4 qubits sob ruído despolarizador acumulado nas portas de 2 qubits.",
        "Avaliar o impacto severo do erro de portas de 2 qubits (p₂ = 5%) em circuitos multi-qubit mais profundos.",
        "Queda acentuada de Fidelidade (~0,45–0,60) e Pureza global (~0,30–0,45); distribuição achatada rumo ao ruído uniforme.",
        "Avançado",
        preset(4, noise=True),
        physics_explanation=(
            "Em 4 qubits com 4 passos Suzuki–Trotter de 2ª ordem, cada passo exige múltiplas portas de 2 qubits para simular exp(−i J ZᵢZᵢ₊₁ Δt). "
            "Como cada porta de 2 qubits sofre p₂ = 5% de despolarização, os erros acumulam-se exponencialmente com a profundidade do circuito!"
        ),
        results_breakdown=(
            "• Fidelidade e Pureza caem drasticamente em comparação à 'Cadeia de Ising' ideal, pois o ensemble aproxima-se da mistura uniforme I/16 (onde cada bitstring teria 6,25%).\n"
            "• A energia ⟨H⟩ também desloca-se em direção a zero (traço médio do Hamiltoniano)."
        ),
        bloch_behavior=(
            "Acompanhe os 4 vetores na Esfera de Bloch 3D passo a passo com a referência ideal tracejada ligada: a cada passo Trotter, as setas coloridas encolhem visivelmente em relação às setas tracejadas brancas!"
        ),
        exploration_tip=(
            "Use esta execução como base em 'Estudos e varreduras → Estudar passos Trotter e ruído' para descobrir quantos passos Trotter minimizam o erro total!"
        ),
    ),
    ExampleDefinition(
        "negative-coupling",
        "Ising Ferromagnético · Acoplamento Negativo (J < 0)",
        "Inversão do sinal da interação ZZ (J = −1,0) favorecendo alinhamento paralelo dos spins.",
        "Compreender a convenção física de sinais em H = +J ∑ ZᵢZᵢ₊₁ + h ∑ Xᵢ e seu reflexo direto na Energia ⟨H⟩.",
        "Fidelidade = 1,0000; Energia ⟨H⟩ positiva/negativa invertida frente a J = +1 e evolução em quadrante oposto no Bloch 3D.",
        "Intermediário",
        preset(3, J=-1, h=0.5, state="plus"),
        physics_explanation=(
            "Na convenção H = +J ∑ ZᵢZᵢ₊₁ + h ∑ Xᵢ, escolher J = −1,0 torna energeticamente favoráveis estados com spins vizinhos paralelos (|000⟩ e |111⟩ têm energia ZZ negativa −2,0), "
            "caracterizando acoplamento ferromagnético."
        ),
        results_breakdown=(
            "• Em |+++⟩ inicial, ⟨ZZ⟩ = 0 e ⟨X⟩ = +1 para cada um dos 3 spins, resultando em Energia ⟨H⟩ ≈ +1,5000 (3 × 0,5).\n"
            "• As probabilidades em Z desenvolvem reforço nos estados alinhados '000' e '111' em comparação ao caso antiferromagnético J = +1."
        ),
        bloch_behavior=(
            "Os vetores giram no sentido oposto ao redor do eixo equatorial quando comparados a J = +1, refletindo a conjugação temporal da fase de interação ZZ."
        ),
        exploration_tip=(
            "Troque J entre −1,0 e +1,0 salvando as duas execuções e compare suas curvas e esferas de Bloch em 'Comparar execuções'."
        ),
    ),
    ExampleDefinition(
        "thermal-ising",
        "Limite Quântico de Coerência (T₁ < T₂ ≤ 2T₁)",
        "Cadeia de Ising de 3 qubits operando na região estritamente quântica onde T₂ (100 µs) supera T₁ (70 µs).",
        "Explorar o regime físico válido T₁ < T₂ ≤ 2T₁ onde a defasagem pura é baixa e a coerência é limitada apenas pelo relaxamento energético.",
        "Execução válida com Fidelidade ~0,98 e perda gradual de pureza proporcional ao número de portas de 2 qubits.",
        "Avançado",
        preset(3, noise=True, kind="Termico", t1_us=70, t2_us=100),
        physics_explanation=(
            "Muitos iniciantes supõem que T₂ deve ser menor que T₁, mas a relação física fundamental de canais Markovianos é 1/T₂ = 1/(2T₁) + 1/T_φ, o que permite T₂ até o dobro de T₁ (limite atingido quando a defasagem pura 1/T_φ → 0). "
            "Com T₁ = 70 µs, qualquer T₂ até 140 µs é completamente positivo e fisicamente realizável!"
        ),
        results_breakdown=(
            "• Fidelidade final próxima de 0,97–0,99 (muito superior ao despolarizador padrão de 5%), com leve assimetria favorecendo estados com mais bits '0' devido ao decaimento energético T₁."
        ),
        bloch_behavior=(
            "Diferente da despolarização (que encolhe para a origem (0,0,0)), o canal térmico desloca o centro de contração levemente em direção ao polo norte |0⟩ (+Z)."
        ),
        exploration_tip=(
            "Abra a configuração e tente digitar T₂ = 150 µs (> 2×70 µs): veja a validação física explicar o limite 2T₁ e oferecer correção automática!"
        ),
    ),
)


def get_example(identifier):
    for example in EXAMPLES:
        if example.id == identifier:
            return example
    raise ValueError("Exemplo desconhecido")


def create_example_config(identifier):
    return get_example(identifier).create_config()
