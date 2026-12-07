"""Base de ajuda científica estruturada por tópico e manual operacional."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class HelpTopic:
    key: str
    category: str
    title: str
    summary: str
    formula: str
    physics: str
    simulator_impact: str
    limits: str
    related: tuple[str, ...] = ()


HELP_TOPICS: dict[str, HelpTopic] = {
    "Início": HelpTopic(
        key="Início",
        category="Fluxo do Laboratório",
        title="Como trabalhar no Entrela",
        summary="O Entrela integra preparação (Hamiltoniano ou Circuito de Portas), simulação ideal/ruidosa e inspeção conjunta de estatísticas, Esfera de Bloch 3D e matriz de densidade.",
        formula="Preparar (Hamiltoniano / Circuito)  →  Executar (Ctrl+Enter)  →  Resultados + Bloch 3D + Estado Global",
        physics="Simulações ideais evoluem vetores de estado puros |ψ⟩; simulações ruidosas evoluem matrizes de densidade ρ = ∑ pᵢ |ψᵢ⟩⟨ψᵢ| representando o ensemble estatístico sujeito a canais quânticos.",
        simulator_impact="Cada execução gera um registro imutável com contagens amostrais, estados exatos nos snapshots, fidelidade, pureza global e energia. Editar o formulário ou circuito nunca altera resultados já calculados.",
        limits="1 a 6 qubits · até 200 passos Trotter ou 200 portas · até 1.000.000 shots · Ctrl+/Ctrl- ajusta a escala visual.",
        related=("Qubits", "Circuitos", "Esfera de Bloch", "Fidelidade"),
    ),
    "Qubits": HelpTopic(
        key="Qubits",
        category="Sistema Quântico",
        title="Número de qubits e estado inicial",
        summary="Define a dimensão do espaço de Hilbert do registrador (2ⁿ estados da base computacional) e o estado preparado antes da evolução.",
        formula="dim(ℋ) = 2ⁿ   |   |0…0⟩,  |+…+⟩ = H⊗ⁿ|0…0⟩,  |Φ⁺⟩ = (|00⟩ + |11⟩)/√2",
        physics="Cada qubit extra dobra o número de amplitudes complexas (e quadruplica as entradas da matriz de densidade ρ de 2ⁿ × 2ⁿ). Em bitstrings de medição, o Entrela adota a convenção little-endian do Qiskit: q0 é o bit mais à direita (ex.: em '01', q1=0 e q0=1).",
        simulator_impact="• |0…0⟩: todos os vetores apontam para +Z (polo norte |0⟩).\n• |+…+⟩: aplica Hadamard em cada qubit, alinhando os vetores em +X.\n• Bell |Φ⁺⟩: emaranha 2 qubits com H(q0) + CNOT(q0→q1); o estado global é puro (pureza 100%), mas cada qubit isolado aparece no centro da esfera de Bloch (pureza local 50%).",
        limits="Suporta de 1 a 6 qubits (dimensão até 64×64 na matriz de densidade). A preparação Bell exige exatamente 2 qubits.",
        related=("Hamiltoniano", "Esfera de Bloch", "Pureza"),
    ),
    "Hamiltoniano": HelpTopic(
        key="Hamiltoniano",
        category="Dinâmica Física",
        title="Hamiltoniano de interação de spins",
        summary="Operador hermitiano H que governa a evolução temporal contínua do sistema via equação de Schrödinger U(t) = exp(−iHt).",
        formula="Ising: H = J ∑ ZᵢZᵢ₊₁ + h ∑ Xᵢ   |   Heisenberg: J ∑ (XᵢXᵢ₊₁ + YᵢYᵢ₊₁ + ZᵢZᵢ₊₁)\nXY: H = J ∑ (XᵢXᵢ₊₁ + YᵢYᵢ₊₁)    |   XXZ: J ∑ (XᵢXᵢ₊₁ + YᵢYᵢ₊₁ + 0,5 ZᵢZᵢ₊₁)",
        physics="• J (acoplamento entre vizinhos): controla a energia de interação entre spins adjacentes. Na convenção +J ZᵢZᵢ₊₁, J > 0 favorece antialinhamento e J < 0 favorece alinhamento ferromagnético.\n• h (campo transversal em X): induz rotações e transições quânticas (superposições) no modelo de Ising.\n• Fronteira periódica: conecta o último qubit ao primeiro (anel fechado) quando há 3 ou mais qubits.",
        simulator_impact="Se H comuta com o estado inicial (ex.: |000⟩ sob Heisenberg puro com h=0), as probabilidades permanecem estacionárias e apenas a fase global evolui. Para observar oscilações ricas na esfera de Bloch, combine campo transversal h ≠ 0 ou prepare |+…+⟩.",
        limits="J e h aceitam valores reais positivos, nulos ou negativos (unidades adimensionais com ℏ = 1).",
        related=("Evolução", "Qubits", "Fidelidade"),
    ),
    "Evolução": HelpTopic(
        key="Evolução",
        category="Aproximação Numérica",
        title="Tempo total, passos de Suzuki–Trotter e snapshots",
        summary="Decompõe a evolução exponencial exp(−iHt) em uma sequência de portas quânticas nativas de 1 e 2 qubits através da fórmula de Suzuki–Trotter.",
        formula="U(t) = exp(−iHt) ≈ [ Sₖ(Δt) ]ᴺ,   onde Δt = T / N",
        physics="Quando termos do Hamiltoniano não comutam (como ZZ e X no Ising), exp(−i(A+B)t) ≠ exp(−iAt)exp(−iBt). A decomposição Suzuki–Trotter divide o tempo T em N passos menores Δt:\n• Ordem 2: erro local O(Δt³) e erro global O(T·Δt²).\n• Ordem 4: maior precisão matemática por passo, porém utiliza significativamente mais portas físicas.",
        simulator_impact="Trade-off fundamental em sistemas ruidosos: aumentar os passos Trotter reduz o erro matemático de discretização, mas AUMENTA a profundidade do circuito e a exposição ao ruído físico! Você pode investigar o ponto ótimo exato em 'Estudos e varreduras → Passos Trotter e ruído'.",
        limits="Tempo T > 0 (adimensional, ℏ = 1) · 1 a 200 passos Trotter · Ordem Suzuki 2 ou 4 · Ative 'Salvar snapshots' para animar cada passo na Esfera de Bloch 3D.",
        related=("Hamiltoniano", "Ruído", "Análises"),
    ),
    "Ruído": HelpTopic(
        key="Ruído",
        category="Sistemas Quânticos Abertos",
        title="Modelos de ruído: Despolarizador e Relaxamento Térmico",
        summary="Simula a perda de informação quântica (decoerência e erros de porta) causada pelo acoplamento imperfeito dos qubits com o ambiente.",
        formula="Despolarizador: ℰ(ρ) = (1 − p)ρ + p I/d   |   Térmico: canais T₁ (amplitude damping) + T₂ (dephasing)",
        physics="• Despolarizador: substitui o estado pela mistura máxima com probabilidade p₁ (portas de 1 qubit) e p₂ (portas de 2 qubits, normalmente mais ruidosas).\n• Relaxamento Térmico (T₁ / T₂): modela decaimento energético de |1⟩ para |0⟩ no tempo T₁ e perda de fase relativa no plano XY da esfera de Bloch no tempo T₂ durante a duração física t_gate de cada porta.",
        simulator_impact="Na Esfera de Bloch 3D, o ruído faz o vetor de estado ENCOLHER para o interior da esfera (|r| < 1), reduzindo a Pureza Tr(ρ²) e a Fidelidade frente ao circuito ideal (mostrado pela seta tracejada de referência).",
        limits="p₁, p₂ ∈ [0, 1] · T₁, T₂ > 0 µs · Restrição física fundamental de positividade completa do canal quântico: T₂ ≤ 2 T₁.",
        related=("T₁", "T₂", "Pureza", "Mitigação"),
    ),
    "T₁": HelpTopic(
        key="T₁",
        category="Física do Ruído",
        title="T₁ — Tempo de relaxamento longitudinal (energia)",
        summary="Escala de tempo característica em que um qubit excitado no estado |1⟩ perde energia para o ambiente e decai espontaneamente para |0⟩.",
        formula="P₁(t) = P₁(0) · exp(−t / T₁)",
        physics="Conhecido como amortecimento de amplitude (amplitude damping). Afeta diretamente a coordenada vertical Z da esfera de Bloch, puxando estados para o polo norte |0⟩.",
        simulator_impact="Quanto MENOR o T₁ em relação à duração das portas (ns), mais severa é a relaxação para |0⟩. Valores maiores de T₁ aproximam o comportamento ideal.",
        limits="T₁ > 0 µs (típico em supercondutores educativos: 30 a 200 µs).",
        related=("T₂", "Ruído"),
    ),
    "T₂": HelpTopic(
        key="T₂",
        category="Física do Ruído",
        title="T₂ — Tempo de coerência transversal (defasagem)",
        summary="Escala de tempo em que uma superposição quântica perde sua fase relativa entre |0⟩ e |1⟩.",
        formula="1/T₂ = 1/(2T₁) + 1/T_φ   ⇒   T₂ ≤ 2 T₁",
        physics="Afeta as componentes X e Y da esfera de Bloch (o plano equatorial). Um qubit em |+⟩ = (|0⟩+|1⟩)/√2 perde coerência nas entradas fora da diagonal de ρ com fator exp(−t/T₂), encolhendo horizontalmente rumo ao eixo Z.",
        simulator_impact="Se você inserir T₂ > 2T₁, o canal deixaria de ser completamente positivo (não físico); o Entrela bloqueia a execução e oferece um botão para ajustar T₂ ao limite físico 2T₁ em 1 clique.",
        limits="0 < T₂ ≤ 2 T₁ (em µs).",
        related=("T₁", "Ruído", "Esfera de Bloch"),
    ),
    "Shots": HelpTopic(
        key="Shots",
        category="Medição e Estatística",
        title="Shots — Repetições de amostragem na medição",
        summary="Quantidade de vezes que o circuito é preparado e medido na base computacional Z para estimar a distribuição empírica de contagens.",
        formula="Erro padrão amostral: σ(p̂) = √[ p(1 − p) / N_shots ]",
        physics="Pela regra de Born, medir um estado em superposição colapsa-o probabilisticamente em bitstrings (00, 01, 10, 11…). Uma única medição fornece apenas um bitstring; milhares de shots revelam o histograma de probabilidades.",
        simulator_impact="• Aumentar shots reduz a flutuação estatística do histograma e das estimativas ZNE (reduz por fator 2 a cada 4× mais shots).\n• Importante: aumentar shots NÃO elimina ruído físico de decoerência! Além disso, Fidelidade, Pureza e Energia no Entrela são calculadas exatamente a partir de |ψ⟩ ou ρ do simulador.",
        limits="1 a 1.000.000 shots por execução (padrão recomendado: 4.096 ou 8.192).",
        related=("Semente", "Mitigação", "Reprodutibilidade"),
    ),
    "Semente": HelpTopic(
        key="Semente",
        category="Reprodutibilidade",
        title="Semente pseudoaleatória (Seed)",
        summary="Número inteiro que fixa a sequência pseudoaleatória da amostragem de shots para reprodução científica determinística.",
        formula="Seed ∈ [0, 2³² − 1]   |   Vazio = semente gerada e gravada automaticamente",
        physics="Experimentos reais apresentam flutuação quântica irreprodutível tiro a tiro; em simulação numérica, fixar a semente garante que outra pessoa obtenha exatamente as mesmas contagens amostrais sob o mesmo ambiente.",
        simulator_impact="Mesmo deixando o campo em branco, o Entrela sorteia e grava a 'Semente efetiva' nos metadados da execução, permitindo reexecutar identicamente depois.",
        limits="Inteiro de 0 a 4.294.967.295 ou vazio para sorteio automático.",
        related=("Shots", "Reprodutibilidade"),
    ),
    "Circuitos": HelpTopic(
        key="Circuitos",
        category="Editor Visual de Portas",
        title="Construção e edição de circuitos quânticos",
        summary="Monte algoritmos porta a porta usando arrastar-e-soltar da paleta para qualquer qubit, clique direto nos fios ou modelos prontos.",
        formula="Portas 1q (H, X/NOT, Y, Z, S, T, RX, RY, RZ, U)  +  Controladas (CNOT/CX, CZ, CY, CH, Toffoli/CCNOT)  +  Conjuntas (SWAP, RXX, RYY, RZZ)",
        physics="Cada linha horizontal representa um qubit inicializado em |0⟩, evoluindo da esquerda para a direita por transformações unitárias U (onde U†U = I), seguidas de medição na base Z.",
        simulator_impact="• Arraste uma porta da paleta diretamente sobre q0, q1, q2… ou escolha o fio alvo ativo.\n• Arraste portas já inseridas verticalmente para trocar de qubit ou horizontalmente para mudar a ordem temporal.\n• Cada porta gera um snapshot intermediário para você inspecionar passo a passo na Esfera de Bloch 3D!",
        limits="1 a 6 qubits · até 200 portas · Ângulos aceitam expressões simbólicas em radianos como pi/2, -pi/4, 2*pi/3 ou decimais.",
        related=("Esfera de Bloch", "Qubits", "Ruído"),
    ),
    "Esfera de Bloch": HelpTopic(
        key="Esfera de Bloch",
        category="Visualização de Estados",
        title="Esfera de Bloch 3D e telemetria etapa por etapa",
        summary="Representação geométrica tridimensional do estado reduzido ρₖ de cada qubit individual ao longo de todos os snapshots da simulação.",
        formula="ρₖ = Tr_{≠k}(ρ) = ½ (I + x X + y Y + z Z),   com  r = (⟨X⟩, ⟨Y⟩, ⟨Z⟩)  e  |r| ≤ 1",
        physics="• Superfície da esfera (|r| = 1): estado localmente PURO (pureza local = 100%). Polos: +Z = |0⟩, −Z = |1⟩, +X = |+⟩, −X = |−⟩, +Y = |+i⟩, −Y = |−i⟩.\n• Interior da esfera (|r| < 1): estado localmente MISTO. Isso ocorre por DUAS razões físicas distintas: (1) ruído/decoerência com o ambiente (pureza global < 100%) ou (2) EMARANHAMENTO com outros qubits (pureza global = 100%, mas pureza local < 100%, como no par de Bell onde |r| = 0!).",
        simulator_impact="Use o painel lateral ao vivo e os controles Anterior / Reproduzir / Próximo para ver exatamente o que cada porta ou instante t mudou em P(|0⟩), P(|1⟩), ⟨X⟩, ⟨Y⟩, ⟨Z⟩ e % de pureza, além de ativar os rótulos |0⟩, |1⟩, ±1, ±i diretamente na esfera.",
        limits="Exibe estados realmente calculados nos snapshots (nunca inventa interpolações artificiais entre portas).",
        related=("Pureza", "Fidelidade", "Circuitos"),
    ),
    "Fidelidade": HelpTopic(
        key="Fidelidade",
        category="Métricas Quânticas",
        title="Fidelidade de estado F(ρ, σ)",
        summary="Mede a proximidade física entre o estado final obtido na simulação e o estado ideal de referência do mesmo circuito sem ruído.",
        formula="F(ρ, |ψ_ideal⟩) = ⟨ψ_ideal| ρ |ψ_ideal⟩ ∈ [0, 1]   (convenção de Uhlmann ao quadrado)",
        physics="F = 1 (100%) indica coincidência exata com a evolução ideal sem ruído; valores menores quantificam a degradação acumulada pelas portas ruidosas.",
        simulator_impact="Na tela principal de Resultados, F compara o circuito executado contra o MESMO circuito Suzuki–Trotter sem ruído (isolando o efeito do ruído). Para medir o erro de discretização de Trotter contra a exponencial matricial exata exp(−iHt), utilize 'Estudos e varreduras'.",
        limits="Adimensional no intervalo [0, 1] (0% a 100%).",
        related=("Pureza", "Ruído", "Análises"),
    ),
    "Pureza": HelpTopic(
        key="Pureza",
        category="Métricas Quânticas",
        title="Pureza global vs. Pureza local — Tr(ρ²)",
        summary="Quantifica se um sistema ou subsistema encontra-se em um estado quântico puro coerente ou em uma mistura estatística.",
        formula="γ = Tr(ρ²) ∈ [1/d, 1]   |   Para 1 qubit: γ_local = ½ (1 + |r|²) ∈ [0,5 ; 1,0]",
        physics="Compare sempre Pureza Global com Pureza Local:\n• Global = 100% e Local = 100%: estado puro separável (produto).\n• Global = 100% e Local = 50%: estado puro maximamente EMARANHADO (ex.: estado de Bell).\n• Global < 100%: houve perda real de informação para o ambiente (ruído/decoerência).",
        simulator_impact="Inspecione também a aba 'Estado Global e Matriz ρ' para ver a Entropia de von Neumann S(ρ) em bits e a Negatividade de emaranhamento entre partições.",
        limits="De 1/2ⁿ (mistura máxima global) até 1,0 (100% puro).",
        related=("Esfera de Bloch", "Fidelidade", "Ruído"),
    ),
    "Mitigação": HelpTopic(
        key="Mitigação",
        category="Mitigação de Erros (NISQ)",
        title="Zero-Noise Extrapolation (ZNE)",
        summary="Técnica de pós-processamento que amplifica intencionalmente o ruído do circuito em fatores conhecidos (1×, 3×, 5×) e extrapola o valor esperado ⟨Z⟩ para o limite de ruído zero.",
        formula="Dobramento unitário (gate folding): U → U (U†U)ᵏ   ⇒   Ajuste linear ou quadrático λ → 0",
        physics="Como U†U = I idealmente, inserir pares U†U não altera a lógica ideal, mas triplica ou quintuplica a ação do ruído físico nas portas. Medindo ⟨Zₖ⟩ para λ ∈ {1, 3, 5}, ajusta-se um polinômio até λ = 0.",
        simulator_impact="ZNE reduz o viés sistemático de um observável ⟨Z⟩, mas aumenta a variância amostral e NÃO reconstrói uma matriz de densidade mitigada nem garante melhora quando o ruído já saturou exponencialmente.",
        limits="Requer uma execução ruidosa ativa · Fatores efetivos 1, 3 e 5 · Exibe intervalos de Wilson e erro padrão plug-in.",
        related=("Ruído", "Shots", "Análises"),
    ),
    "Análises": HelpTopic(
        key="Análises",
        category="Investigação Científica",
        title="Estudos paramétricos, convergência e mapas de calor",
        summary="Automatiza baterias controladas de simulações variando tempo, passos Trotter, intensidade de ruído ou orçamento de shots.",
        formula="8 protocolos: Evolução temporal · Convergência Trotter · Varredura 1D · Trotter×Ruído ·Mapa de calor 2D · Benchmark ZNE · Estabilidade ZNE · Orçamento igual de shots",
        physics="Permite responder perguntas científicas completas — como localizar o número ótimo de passos Trotter sob ruído finito ou mapear regiões de estabilidade de mitigação.",
        simulator_impact="Todas as curvas e matrizes geradas preservam proveniência completa, podem ser salvas em protocolos reproduzíveis e exportadas em CSV, PNG/SVG/PDF ou pacotes ZIP.",
        limits="Mapas de calor calculam até 64 pontos reais no simulador local, com cancelamento cooperativo a qualquer instante.",
        related=("Evolução", "Mitigação", "Comparações"),
    ),
    "Comparações": HelpTopic(
        key="Comparações",
        category="Análise Comparativa",
        title="Comparação controlada entre duas execuções (A vs. B)",
        summary="Sobrepõe distribuições, métricas, diferenças de parâmetros e esferas de Bloch 3D sincronizadas de dois experimentos salvos.",
        formula="ΔF = F_B − F_A,   Δγ = γ_B − γ_A,   Distância de variação total (TVD) nas medições",
        physics="Ideal para contrastar o mesmo protocolo sem ruído vs. com ruído, despolarização vs. relaxamento térmico, ou J positivo vs. J negativo.",
        simulator_impact="Ao escolher A e B, os estados e curvas são carregados automaticamente e as diferenças de configuração são destacadas no topo antes dos gráficos.",
        limits="Requer dois registros distintos; comparações 3D sincronizadas verificam compatibilidade de qubits e grade temporal.",
        related=("Fidelidade", "Esfera de Bloch", "Reprodutibilidade"),
    ),
    "Reprodutibilidade": HelpTopic(
        key="Reprodutibilidade",
        category="Rigor Científico",
        title="Histórico imutável, sementes e verificação de reprodução",
        summary="Cada execução armazena parâmetros exatos, estados complexos, contagens, semente efetiva e versões do ambiente científico.",
        formula="JSON integral + manifesto SHA-256 + verificação numérica automática ao reexecutar",
        physics="Garante rastreabilidade completa: você pode reabrir qualquer execução antiga, inspecionar seu circuito porta a porta, reutilizar sua configuração como novo rascunho ou verificar reprodutibilidade.",
        simulator_impact="Importar um JSON ou pacote ZIP cria sempre uma cópia independente, sem sobrescrever seus experimentos existentes.",
        limits="Reprodução bit a bit de amostras depende da mesma versão de Qiskit Aer e da mesma semente efetiva.",
        related=("Semente", "Documentação", "Protocolos"),
    ),
    "Protocolos": HelpTopic(
        key="Protocolos",
        category="Gestão de Pesquisa",
        title="Protocolos salvos, anotações e referências",
        summary="Documente pergunta científica, hipótese, variáveis controladas e interpretação junto às execuções e análises do projeto.",
        formula="Projeto  →  Experimentos + Protocolos de Estudo + Evidências + Relatório A4",
        physics="Separa metadados investigativos dos dados brutos: editar anotações, títulos ou referências nunca altera contagens, estados ou métricas calculadas.",
        simulator_impact="Protocolos salvos em Estudos permitem recarregar parâmetros de varredura e recalcular análises com rastreabilidade.",
        limits="Armazenamento local atômico protegido por trava de arquivo e incluído no backup ZIP do espaço de trabalho.",
        related=("Documentação", "Reprodutibilidade"),
    ),
    "Documentação": HelpTopic(
        key="Documentação",
        category="Relatórios e Exportação",
        title="Exportação científica: PDF A4, ZIP, figuras vetoriais e dados",
        summary="Exporte resultados prontos para artigos, aulas e relatórios técnicos com precisão integral e metadados completos.",
        formula="PDF A4 vetorial (300–600 DPI) · Pacote ZIP com hashes · SVG/PNG · CSV/JSON/LaTeX · GIF didático",
        physics="Figuras e relatórios preservam a distinção rigorosa entre probabilidades exatas do estado, frequências amostrais de shots e estimativas extrapoladas por ZNE.",
        simulator_impact="Na Esfera de Bloch 3D, o botão 'Exportar Bloch…' salva a câmera e o instante exatos em PNG, SVG ou PDF.",
        limits="GIFs animados exportam exclusivamente os snapshots reais simulados, sem quadros inventados.",
        related=("Reprodutibilidade", "Protocolos"),
    ),
    "Configurações": HelpTopic(
        key="Configurações",
        category="Espaço de Trabalho",
        title="Temas, escala da interface (Ctrl+/Ctrl-), acessibilidade e backups",
        summary="Personalize aparência, contraste, tamanho de fonte e backups sem qualquer interferência nos cálculos quânticos.",
        formula="Ctrl + / Ctrl - : ajustar escala (11–24 px)  |  Ctrl + 0 : escala padrão  |  Ctrl + B : menu lateral  |  F11 : apresentação",
        physics="Seis temas científicos otimizados com contraste WCAG auditado adaptam simultaneamente painéis Qt, gráficos Matplotlib, Esfera de Bloch 3D e diagramas de circuito.",
        simulator_impact="O backup completo exporta experimentos, circuitos, estudos, anotações e preferências em um único arquivo ZIP verificável.",
        limits="Alterações visuais são salvas automaticamente e aplicadas em tempo real.",
        related=("Início", "Documentação"),
    ),
    "Conceitos": HelpTopic(
        key="Conceitos",
        category="Base Teórica",
        title="Catálogo de conceitos quânticos e circuitos demonstrativos",
        summary="15 fichas teóricas completas cobrindo qubits, superposição, interferência, emaranhamento, portas, algoritmos e ruído.",
        formula="Definição → Intuição Física → Matemática → Visualização → Circuito Executável → Exercício Comentado",
        physics="Os conceitos com demonstração prática abrem circuitos reais diretamente no Editor de Circuitos para você executar, modificar portas e observar na Esfera de Bloch 3D.",
        simulator_impact="Protocolos que exigem medições intermediárias condicionais (como teletransporte completo) ou grande número de qubits (Shor geral) são apresentados conceitualmente com transparência sobre os limites do simulador.",
        limits="15 conceitos verificados analiticamente, sem dependência de conexão externa.",
        related=("Circuitos", "Esfera de Bloch", "Qubits"),
    ),
}

TOPIC_ALIASES: dict[str, str] = {
    "J — acoplamento": "Hamiltoniano",
    "h — campo": "Hamiltoniano",
    "Estado inicial": "Qubits",
    "Tempo total (ℏ=1)": "Evolução",
    "Passos Trotter": "Evolução",
    "Ordem Suzuki": "Evolução",
    "Despolarização 1q": "Ruído",
    "Despolarização 2q": "Ruído",
    "Modelo de ruído": "Ruído",
    "Duração de porta 1q": "Ruído",
    "Duração de porta 2q": "Ruído",
}


def resolve_help_topic(topic: str) -> HelpTopic:
    canonical = TOPIC_ALIASES.get(topic, topic)
    return HELP_TOPICS.get(canonical, HELP_TOPICS["Início"])


def _build_welcome_html() -> str:
    sections = [
        '<h1 id="Início">Guia Científico e Operacional do Entrela</h1>',
        "<p>Consulte abaixo o guia estruturado da plataforma ou utilize o botão <b>?</b> em qualquer parâmetro para abrir sua ficha física e matemática dedicada. Use <b>Ctrl +</b> e <b>Ctrl −</b> para ajustar o tamanho da interface a qualquer momento.</p>",
    ]
    for key, item in HELP_TOPICS.items():
        heading_attr = f' id="{key}"' if key != "Início" else ""
        sections.append(
            f"<h2{heading_attr}>{item.title}</h2>"
            f"<p><b>{item.category}:</b> {item.summary}</p>"
            f"<p><code>{item.formula}</code></p>"
            f"<p>{item.physics.replace(chr(10), '<br>')}</p>"
            f"<p><b>No simulador:</b> {item.simulator_impact.replace(chr(10), '<br>')}</p>"
            f"<p><i>Limites e parâmetros:</i> {item.limits}</p>"
        )
    return "\n".join(sections)


WELCOME_HTML = _build_welcome_html()
