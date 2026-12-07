# Compilação Completa da Reforma e Modernização — Entrela

Data: 07/12/2026 · Branch: `evolucao_entrela` · Documento complementar a [`auditoria-interface.md`](auditoria-interface.md)
Status: **Decisões de produto fechadas + compilação integral de bugs, UX, arquitetura visual e refatoração.**

---

## 1. Decisões Definidas para a Nova Interface

| # | Decisão | Direção Aprovada |
|---|---|---|
| **1** | **Navegação principal** | **Navegação lateral otimizada**, retrátil (ícone + rótulo / modo compacto só ícone), com agrupamento claro entre preparação e resultados vinculados à execução ativa, badges de atualização e zero menus ocultos duplicados (`Ferramentas` será eliminado). |
| **2** | **Sistema de temas** | **Coleção expandida de temas científicos bem trabalhados**, todos construídos sobre um motor único de tokens semânticos (sem gambiarras de regex em QSS):<br>1. **Entrela Noturno** (`#080C12` / `#111B28`, ciano `#7EC8E3` + âmbar `#D59A54`) — padrão;<br>2. **Azul Petróleo Profundo** (evolução refinada do *Navy* atual com contraste corrigido ≥ 3:1 nas bordas);<br>3. **Obsidiana Grafite** (escuro neutro técnico de baixo cansaço visual para longas sessões);<br>4. **Âmbar Quântico** (escuro quente inspirado em instrumentação óptica/osciloscópios);<br>5. **Papel Científico** (claro editorial de alto contraste para leitura, aulas, projetores e artigos);<br>6. **Alto Contraste Acessível** (WCAG AAA real para baixa visão e projetores difíceis). |
| **3** | **Escopo estrutural** | **Reforma grande e completa**, incluindo desde já a reconstrução da casca e interação do **Editor de Circuitos**, Esfera de Bloch, Fluxo Simulação ↔ Resultados, Exemplos, Ajuda Contextual e Responsividade/Escala. |
| **4** | **Terminologia acadêmica** | Renomear **"Referência no TCC"** para **"Referência"** na interface, preservando 100% da compatibilidade com arquivos e dados já salvos. |
| **5** | **Substituição do modo "Passo a passo vs. Avançado"** | **Visão única, direta e intuitiva (Progressive Disclosure):** eliminar o seletor artificial *"Passo a passo / Todos os parâmetros"* e os botões *"Anterior / Próxima etapa"* que escondem campos. Em seu lugar: um **painel contínuo e limpo** onde os parâmetros essenciais ficam imediatamente visíveis, agrupados por blocos claros (*Sistema*, *Hamiltoniano / Modelo*, *Evolução*, *Ruído*, *Amostragem*), com subopções avançadas recolhíveis no próprio bloco, predefinições rápidas em 1 clique e resumo/dica física inline. |

---

## 2. Diagnóstico Técnico dos Problemas Relatados no Uso Real

Todos os problemas observados durante a navegação foram rastreados até a linha exata de código que os provoca:

### 2.1. Desconexão entre Simulação, Resultados e Esfera de Bloch 3D (o maior problema de fluxo)
- **Sintoma:** O usuário configura e roda uma simulação única, vê números parciais ali mesmo, mas os desdobramentos dessa mesma execução (Gráficos, Esfera de Bloch 3D, Matriz de Densidade/Estado Global, Circuito Executado, Dados, Mitigação ZNE) ficam espalhados em itens separados de navegação, sem vínculo visual claro e sem qualquer indicação de que o Estado 3D ou outras vistas receberam dados novos.
- **Causa no código:**
  - `SimulationPage` possui um mini-painel `source_view` (`gui/pages/simulation.py:242-260`) e `CircuitEditor` possui `CircuitEvidence` embutido, enquanto `ResultsPage` (`gui/pages/results.py`), `BlochPage` (`gui/pages/bloch.py`) e `CircuitInspector` vivem como páginas separadas remendadas por `ExperimentWorkspace` (`gui/pages/experiment_workspace.py:137-230`), que esconde `tabBar()` internas e alterna entre `ActivityTabs`, `ObservationTabs` e um `QComboBox` (`view_selector`) que aparece e desaparece conforme a rota.
  - Não existe um **Contexto de Execução Ativa** visível na navegação nem **badges de "Novo resultado / N snapshots prontos"**, nem uma **Central Unificada de Resultados da Execução** onde Estatísticas, Evolução, Esfera de Bloch 3D e Estado Global coexistam de forma integrada.

### 2.2. Só é possível inserir portas no primeiro qubit (`q0`) e arrastar para outro qubit não funciona
- **Sintoma:** Clicar numa porta (ex.: Hadamard) coloca-a sempre em `q0`; tentar colocar outra em `q1` joga em `q0` de novo; tentar arrastar a porta para a linha `q1` no desenho não muda o qubit.
- **Causa no código (comprovada):**
  1. Em `gui/widgets/circuit_editor.py:1130-1139` (`_add`), toda porta criada usa `tuple(range(arity))` fixo — portanto portas de 1 qubit nascem **sempre** em `(0,)` (`q0`) e portas de 2 qubits nascem **sempre** em `(0, 1)`. Além disso, mudar o qubit no inspetor lateral exige clicar manualmente em `"Aplicar alterações"` (`_apply_gate`, linha 1141).
  2. Em `gui/widgets/circuit_canvas.py:139-148` (`GateItem.mouseReleaseEvent`), o código faz `self.setPos(self._press_x, 0)` e calcula apenas `round((x - LEFT) / COLUMN)`, **descartando totalmente o eixo vertical `Y` (a linha do qubit)**! Não há *drag-and-drop* da paleta para um fio `(qubit, coluna)`, nem clique num fio alvo para selecionar o qubit ativo de inserção, nem arraste vertical de porta entre fios.

### 2.3. Ausência de nomes universais de portas quânticas (como `CNOT`)
- **Sintoma:** Portas fundamentais como **CNOT** não aparecem com seu nome padrão na paleta ou na busca, dificultando montar um estado de Bell ou circuitos clássicos.
- **Causa no código:** Em `gui/widgets/circuit_guidance.py:7-20` (`GATE_NAMES`), `cx` está rotulado apenas como `("CX", "X controlado")`. Faltam nomes consagrados e sinônimos de busca:
  - `cx` → **CNOT (CX · NOT Controlado)**
  - `ccx` → **Toffoli (CCNOT · CCX)**
  - `x` → **Pauli-X (NOT · Bit-flip)**
  - `y` → **Pauli-Y**
  - `z` → **Pauli-Z (Phase-flip)**
  - `h` → **Hadamard (Superposição)**
  - `p` → **Fase P (Phase / U1)**
  - `id` → **Identidade I (Espera / Idle)**
  - `sx` → **√X (Raiz de NOT)**

### 2.4. Botões de "Próximo" e "Anterior" cortados (apenas outline vazio) e itens de lista quebrados
- **Sintoma:** Em várias telas/barras aparecem botões de avançar/voltar apenas com a borda (outline) vazia, sem texto nem seta dentro, e listas exibem itens truncados ou mal quebrados.
- **Causas no código (comprovadas):**
  1. **Regra global destrutiva em `QToolButton` (`gui/theme.py:127`):** `QToolButton { background: ...; border: 1px solid ...; border-radius: 6px; padding: 6px; }` atinge os botões internos de rolagem (`QTabBar QToolButton` / `QTabBar::scroller`, usados para "Anterior / Próximo" nas abas com `setUsesScrollButtons(True)` em `topbar.py:79`, `content_tabs.py:15`, `experiment_workspace.py:120,141`, `comparison.py:149`, `simulation.py:172`). Como o scroller nativo tem ~16–20 px de largura, `padding: 6px` (12 px horizontais) + `2 px` de borda esmagam o ícone da seta a **0 px**, restando apenas o retângulo vazio do outline!
  2. **Remoção forçada de rótulo em modo compacto (`gui/pages/bloch.py:358-365`):** `_adapt_transport` faz `button.setText('')` em `Anterior` e `Próximo` quando `width < 1180 * (font / 15)`, deixando botões fantasma que em foco/hover mostram contorno desproporcional.
  3. **Sobreposição no rodapé do `ConfigPanel` (`gui/panels/config_panel.py:265-273`):** Os botões `Anterior` e `Próxima etapa` comprimem a área de rolagem acima e cortam o bloco `Prévia ideal de preparação`.
  4. **Listas quebradas (`gui/theme.py:120-122`, `dashboard.py`, `analysis.py`, `examples.py`):** `QListWidget` usa `padding: 10px` fixo por item sem `wordWrap`/delegate de múltiplas linhas nem largura mínima calculada pela métrica da fonte, truncando textos com reticências precoces ou quebrando linhas sobrepostas quando a fonte escala.

### 2.5. Esfera de Bloch "seca", muda sem contexto numérico nem marcações físicas na esfera
- **Sintoma:** Ao percorrer os snapshots da simulação, vê-se apenas a esfera e o vetor girando/encolhendo, sem leitura imediata do que mudou nas estatísticas, probabilidades, pureza e operação aplicada, e sem referências de estado na própria esfera (`|0⟩`, `|1⟩`, `|+⟩`, `|-⟩`, `|+i⟩`, `|-i⟩`).
- **Causas no código:**
  1. `BlochCanvas.setup` (`gui/widgets/bloch_canvas.py:99-111`) plota apenas semieixos positivos `X`, `Y`, `Z`, sem estados de base nos 6 polos (`|0⟩`, `|1⟩`, `|+⟩`, `|−⟩`, `|+i⟩`, `|−i⟩` / `+1, -1, +i, -i`), sem equador destacado e sem linhas tracejadas de projeção $(x, y, z)$.
  2. Em `BlochPage` (`gui/pages/bloch.py:216-303`), os dados científicos do instante (`Etapa selecionada`, `Estados locais dos qubits`, `Métricas temporais`) estão **ocultos atrás de um dropdown (`inspector_selector`)** que abre por padrão em `"Câmera e visualização"`, e a seção `details_section` inicia recolhida (`expanded=False`).

### 2.6. Simulações com experimentos pré-definidos (Exemplos) rasas e visualmente pobres
- **Sintoma:** A tela de exemplos mostra uma lista crua à esquerda e poucas linhas genéricas à direita, sem explicar de verdade a física nem detalhar os resultados esperados.
- **Causa no código:** `core/examples.py:25-61` define textos de 5 a 10 palavras por campo e `gui/pages/examples.py:73-84` concatena tudo num único `QLabel` simples, sem cartões visuais, sem equações/circuito explicado passo a passo, sem tabela/resumo dos resultados esperados (distribuição de probabilidades, pureza global vs. local, vetor de Bloch esperado, efeito do ruído) e sem ação rápida **"Executar agora e ver resultados"**.

### 2.7. Ajuda ruim: um único texto HTML gigante com salto por âncora
- **Sintoma:** Clicar nos botões `?` abre uma lateral com um texto único enorme (`WELCOME_HTML`) e apenas rola até um subtítulo, com explicações curtas e pouco úteis.
- **Causa no código:** `gui/manual.py:2-88` concentra 17 tópicos num único HTML estático de ~85 linhas, e `MainWindow._show_help` (`gui/main_window.py:505-525`) usa `scrollToAnchor(topic)` + `find(topic)` num `QDockWidget`.

### 2.8. Falta de zoom de interface (`Ctrl +` / `Ctrl -` / `Ctrl 0`) e de adaptação automática ao monitor
- **Sintoma:** Não é possível aumentar/diminuir rapidamente a fonte e a escala da interface pelo teclado, e a janela não se adapta inteligentemente à resolução/escala do monitor atual.
- **Causa no código:** `_build_commands` (`gui/main_window.py:400-414`) não registra `Ctrl++`, `Ctrl+=`, `Ctrl+-`, `Ctrl+0` nem `Ctrl+Roda` global; `MainWindow.__init__` (`linha 121`) fixa `resize(1440, 900)` e fonte `15 px` sem ler `screen().availableGeometry()` para ajustar geometria inicial, tamanho base de fonte e larguras proporcionais de splitters.

---

## 3. Compilação Completa de Tudo o que Será Construído, Corrigido e Refatorado

### Pilar A — Arquitetura de Navegação Lateral e Fluxo Unificado de Execução
1. **Nova Sidebar Lateral Otimizada (sempre visível, retrátil com `Ctrl+B`):**
   - **Início / Projetos:** retomada rápida, projetos recentes com métricas e status.
   - **Bancada de Simulação (Fluxo Integrado):**
     - **1. Preparar:** *Hamiltoniano* ou *Editor de Circuitos* (alternância clara ou abertura direta).
     - **2. Resultados da Execução** *(com badge dinâmico, ex.: `● Novo · 5 etapas` quando uma simulação termina)* — reunindo num **único painel coeso e interligado** (sem precisar caçar no menu):
       - **Visão Geral & Estatísticas** (contagens, probabilidades com erro amostral, fidelidade, pureza, energia e interpretação automática lado a lado);
       - **Esfera de Bloch 3D & Evolução Passo a Passo** (com painel ao vivo sincronizado);
       - **Estado Global & Matriz de Densidade** (entropia de von Neumann, negatividade por bipartição, mapa visual da matriz $\rho$);
       - **Circuito Executado & Dados Brutos** (inspeção porta a porta com botão *"Ver este instante no Bloch 3D"*).
       - **Modo Dividido opcional (Split View):** ver **Circuito/Curvas + Esfera de Bloch 3D lado a lado** sincronizados pelo mesmo controle de tempo/porta!
   - **Investigação Científica:**
     - *Estudos e Varreduras* (8 estudos com fluxo claro em 3 áreas);
     - *Mitigação de Erros (ZNE)*;
     - *Comparação A/B* (com resumo automático *"O que mudou entre A e B"* no topo).
   - **Acervo & Relatórios:**
     - *Histórico de Execuções*;
     - *Caderno & Exportações* (PDF A4, pacote ZIP, CSV/JSON, figuras).
   - **Biblioteca & Aprendizado:**
     - *Experimentos Guiados (Exemplos ricos)*;
     - *Guia Interativo & Conceitos*.
   - **Rodapé da Sidebar:** *Buscar comando (`Ctrl+K`)* · *Escala (`-` `100%` `+`)* · *Tema rápido* · *Preferências*.
2. **Eliminação das 6 camadas de cabeçalho:** redução para **1 barra de contexto enxuta (44–48 px)** contendo: `Projeto / Experimento Ativo`, chip de estado (`Editando rascunho` · `Simulando…` · `Resultado atualizado`), botão primário contextual (`Executar Ctrl+Enter`) e `Exportar`.
3. **Feedback claro pós-execução:** ao rodar uma simulação, o usuário vê imediatamente uma transição clara (ou banner/aba iluminada com indicadores numéricos) conectando a configuração executada a todas as vistas de resultado daquela execução, deixando explícito qual execução está sendo inspecionada.

### Pilar B — Fundação Visual, Novos Temas, Escala `Ctrl+/Ctrl-` e Responsividade
1. **Motor de Design System limpo (`gui/design/`):**
   - Remoção definitiva do `object.__setattr__(PALETTE, ...)` em dataclass congelada e da substituição de cores/fontes por regex frágil em strings HTML/QSS.
   - `ThemeManager` centralizado com tokens semânticos (`bg_canvas`, `bg_surface`, `bg_elevated`, `border_subtle`, `border_control` ≥ 3:1 WCAG, `text_primary`, `text_secondary`, `accent_primary`, `accent_warm`, `status_*`, `qubit_1..6`).
   - Tipografia unificada: **IBM Plex Sans** para UI + **IBM Plex Mono** embarcada para números, matrizes, ângulos, ket/bra e tabelas (removendo todos os `"Segoe UI"` hardcoded do canvas).
2. **6 Temas Otimizados e Completos** (incluindo estilização sincronizada de gráficos Matplotlib, Esfera de Bloch 3D e Canvas de Circuito):
   - *Entrela Noturno* (padrão autoral `#080C12` + ciano + âmbar);
   - *Azul Petróleo*;
   - *Obsidiana Grafite*;
   - *Âmbar Quântico*;
   - *Papel Científico (Claro)*;
   - *Alto Contraste*.
3. **Zoom Global de Interface e Responsividade Real ao Monitor:**
   - Atalhos globais **`Ctrl +` / `Ctrl =`** (aumentar escala/fonte), **`Ctrl -`** (diminuir escala/fonte) e **`Ctrl 0`** (restaurar escala ideal do monitor), além de indicador visual `90% / 100% / 115% / 130%…` com persistência em `QSettings`.
   - Detecção automática de `screen().availableGeometry()` e DPI na abertura: dimensionamento proporcional da janela (sem estourar telas `1366×768` e aproveitando monitores `1080p`, `1440p` e `4K`), auto-recolhimento inteligente da sidebar em janelas estreitas e tamanhos de splitters calculados em proporção e `fontMetrics()`, nunca em pixels fixos cegos.
4. **Correção definitiva dos botões cortados e listas quebradas:**
   - Estilização explícita de `QTabBar::scroller` e `QTabBar QToolButton` com ícones SVG nítidos e dimensões próprias, eliminando os retângulos vazios só com outline.
   - Eliminação do truncamento precoce em `QListWidget` e combos (delegates com altura dinâmica baseada em fonte, tooltips completos e larguras mínimas elásticas).
   - Padronização de todos os botões `Anterior` / `Próximo` com ícone + texto legível (ou botão de ícone quadrado dedicado com ícone de alto contraste).

### Pilar C — Novo Editor Visual de Circuitos Quânticos
1. **Interação direta nos fios (fim do bug do `q0`):**
   - **Drag-and-drop real da paleta para qualquer fio `q0…q5` e posição temporal** (com prévia visual/"fantasma" de onde a porta vai cair).
   - **Clique para selecionar o fio ativo (`q0`, `q1`, …) ou clique em célula vazia `(qubit, coluna)`** para inserir portas diretamente no qubit desejado.
   - **Arraste 2D completo de portas existentes no canvas:** horizontal para reordenar passo temporal **e vertical para mover a porta de `q0` para `q1`, `q2`, etc.** (para portas controladas como CNOT, arrastar o ponto de controle ou o alvo `⊕` diretamente para outro fio!).
   - **Edição imediata no inspetor:** alterar o qubit ou ângulo atualiza o circuito na hora (com `QUndoStack` para `Ctrl+Z` / `Ctrl+Y`), sem exigir botão extra `"Aplicar alterações"`.
2. **Nomenclatura padrão completa na paleta e no canvas:**
   - Exibição clara de **CNOT** (com símbolo clássico `•`—`⊕` no circuito e rótulo `CNOT / CX` na paleta), **Toffoli (CCNOT)**, **NOT (Pauli-X)**, **Hadamard (H)**, **Pauli-Y**, **Pauli-Z**, **SWAP**, **Fase (S, T, P)**, **Rotações (RX, RY, RZ, U)** e ** Acoplamentos (RXX, RYY, RZZ)**, com busca por nome em português, inglês ou sigla.
3. **Layout focado no circuito:**
   - Barra de ferramentas única, limpa e agrupada (*Arquivo/Modelos* · *Desfazer/Refazer/Editar* · *Qubits* · *Zoom/Ajustar* · *Ruído rápido* · **Executar Circuito**).
   - Canvas ocupando > 65% da área útil; paleta lateral compacta com busca instantânea; inspetor contextual à direita mostrando matriz unitária formatada, efeito físico da porta nos estados base e parâmetros.

### Pilar D — Esfera de Bloch 3D Viva e Painel Científico Sincronizado
1. **Enriquecimento visual da própria Esfera 3D (com checkboxes de camadas):**
   - Checkbox **"Rótulos de estados na esfera"** (ligado por padrão): marcações claras na superfície para **`|0⟩`**, **`|1⟩`**, **`|+⟩`**, **`|−⟩`**, **`|+i⟩`** (`i`) e **`|−i⟩`** (`-i`), além de valores **`+1` / `-1`** opcionais nos eixos.
   - Equador destacado no plano $XY$, meridiano de referência, seta 3D com ponta visível, projeções tracejadas do vetor sobre os eixos $(x, y, z)$ e esfera translúcida mais bem enquadrada (ocupando de fato o viewport!).
2. **Painel de Telemetria Científica Ao Vivo (sempre visível ao lado/abaixo da esfera, acompanhando cada etapa):**
   - **Cabeçalho da Etapa Atual:** ex. *"Etapa 2 de 5 · Após porta CNOT(q0 → q1)"* ou *"Instante t = 0,50 (passo Trotter 2/4)"*, explicando **o que acabou de atuar no sistema**.
   - **Cartões ao vivo por Qubit (`q0`, `q1`, …):**
     - Coordenadas de Bloch: $\langle X \rangle, \langle Y \rangle, \langle Z \rangle$ com barra visual $[-1, +1]$;
     - Probabilidades de medição na base Z: **$P(|0\rangle) = 50,0\%$** e **$P(|1\rangle) = 50,0\%$**;
     - **Pureza local em % e valor** (ex.: `50,0% (0,5000) — estado misto / emaranhado`) + comprimento do vetor $|\vec{r}|$;
     - Ângulos esféricos $(\theta, \phi)$ e mini-matriz densidade reduzida $\rho_q$;
     - **Delta ($\Delta$) em relação à etapa anterior** (destacando exatamente o que mudou naquele passo!).
   - **Resumo Global do Instante:** Fidelidade instantânea $F(t)$, Pureza global $\text{Tr}(\rho^2)$, Energia $\langle H \rangle$ e alerta didático automático (ex.: *"Pureza global = 100%, mas pureza de q0 = 50%: os qubits estão emaranhados, por isso o vetor local encolheu para o centro da esfera"*).
   - **Mini-curva temporal interativa com cursor sincronizado:** clicar em qualquer ponto da curva de fidelidade/pureza move a esfera 3D imediatamente para aquele instante.

### Pilar E — Configuração Intuitiva (Sem Wizard Artificial) e Galeria Rica de Experimentos
1. **Configuração de Simulação Unificada:**
   - Fim do dropdown `"Passo a passo / Todos os parâmetros"` e dos botões `"Anterior / Próxima etapa"`.
   - Formulário fluido em duas áreas: **Parâmetros do Experimento** (com valores claros, sliders + caixas numéricas com unidades, presets de ruído e validação inline instantânea) + **Painel Vivo de Protocolo e Prévia** (mostrando o Hamiltoniano matemático montado, ex.: $H = 1,0\sum Z_i Z_{i+1} + 0,5\sum X_i$, circuito de preparação sem cortes, custo estimado e diagnóstico físico do que esperar).
2. **Nova Galeria de Experimentos Pré-definidos (Exemplos):**
   - Cartões visuais organizados por trilha (*Primeiros Passos*, *Emaranhamento e Portas*, *Modelos de Spin*, *Ruído e Decoerência*).
   - Ficha completa ao selecionar um experimento:
     - **Contexto físico e motivação** (explicação clara e aprofundada, não uma frase telegráfica);
     - **Circuito / Hamiltoniano visual**;
     - **O que esperar nos resultados** (distribuição de medições esperada, comportamento na Esfera de Bloch, valores esperados de Fidelidade, Pureza Global vs. Local e efeito do ruído);
     - **O que experimentar alterar** (sugestões práticas de exploração);
     - Dois botões claros: **▶ Executar e Explorar Resultados** (1 clique!) e **✎ Abrir Cópia para Editar**.

### Pilar F — Novo Sistema de Ajuda Contextual e Central de Aprendizado
1. **Fim do paredão HTML único (`WELCOME_HTML`):**
   - Clicar em `?` ao lado de qualquer parâmetro abre um **Popover / Painel Contextual dedicado somente àquele tópico**, com design limpo contendo:
     1. *O que é* (explicação intuitiva);
     2. *Formulação física / matemática* (bem formatada);
     3. *Impacto prático na simulação* (o que acontece ao aumentar ou diminuir);
     4. *Faixa recomendada e limites* (ex.: por que $T_2 \le 2T_1$, diferença entre erro de Trotter e ruído físico);
     5. Botão opcional *"Ver conceito completo / abrir exemplo relacionado"*.
2. **Central "Aprender" redesenhada:**
   - Tópicos independentes navegáveis por categoria, busca com filtro em tempo real, cartões de resumo, tabelas comparativas, diagramas e botões *"Testar agora no simulador"*.

### Pilar G — Estudos, Mitigação ZNE, Comparações, Histórico e Refatoração Técnica
1. **Estudos, ZNE e Comparação A/B:**
   - Seletores largos sem truncar nomes de execuções; carregamento automático da comparação ao escolher A e B; bloco **"Diferenças entre A e B"** sempre no topo; estados vazios explicativos no lugar de gráficos `0..1` em branco; ZNE em layout de duas colunas (configuração enxuta à esquerda + curva de extrapolação e tabela à direita).
2. **Histórico e Caderno:**
   - Datas legíveis, métricas formatadas com precisão científica consistente (`0,9842` em vez de `1`), botão de ação rotulado, coluna `"Referência"` (sem `"no TCC"`).
3. **Refatoração Arquitetural (sustentação de código limpo):**
   - Quebra da `MainWindow` (2.186 linhas) em controladores coesos (`SessionState`, `JobCoordinator`, `ThemeManager`, `NavigationRegistry`, `ScaleController`, `ExportController`), eliminando os ~25 `hasattr(self, 'projects')`.
   - Modularização de `CircuitEditor` (1.379 linhas) em `GatePalette`, `CircuitToolbar`, `CircuitCanvas`, `GateInspector` e `CircuitDocumentController`.
   - Remoção dos 5 arquivos de código morto (`gui/styles.py`, `collapsible_box.py`, `metric_card.py`, `status.py`, `animation_worker.py`).
   - Preservação integral de `core/` (cálculos quânticos, Qiskit/Aer, modelos de ruído, ZNE, métricas) e compatibilidade com os dados salvos e a suíte de 700 testes (atualizando apenas os testes de UI acoplados à navegação antiga).

---

## 4. Sequência de Execução da Reforma

1. **Fase 1 — Fundação Visual, Temas, Escala (`Ctrl+/Ctrl-`) e Responsividade:**
   - Novo `gui/design/` (tokens + 6 temas + `ThemeManager`), correção de `QTabBar::scroller` / `QToolButton` / listas, fonte `IBM Plex Mono`, `ScaleController` (`Ctrl+`, `Ctrl-`, `Ctrl+0` + adaptação automática ao monitor) e remoção de código morto.
2. **Fase 2 — Nova Navegação Lateral e Fluxo Integrado Simulação ↔ Resultados:**
   - Ativação e modernização da `Sidebar` lateral, barra de contexto única de 48 px, `SessionState` com badges de atualização e **Central Unificada de Resultados da Execução** (integrando Estatísticas, Bloch 3D, Estado Global e Circuito Executado, com opção de vista dividida).
3. **Fase 3 — Novo Editor de Circuitos Quânticos:**
   - Nomes padrão (`CNOT`, `Toffoli`, `NOT`, etc.), *drag-and-drop* da paleta para qualquer qubit, clique por fio/célula, arraste 2D vertical/horizontal entre qubits, edição instantânea sem botão `"Aplicar alterações"` e novo layout com amplo espaço para o circuito.
4. **Fase 4 — Esfera de Bloch 3D Viva e Visualizações Científicas:**
   - Rótulos `|0⟩`, `|1⟩`, `|+⟩`, `|−⟩`, `|+i⟩`, `|−i⟩` e projeções na esfera (com checkboxes), melhor enquadramento 3D e **Painel de Telemetria Ao Vivo** por etapa (probabilidades, % de pureza, coordenadas, $\Delta$ por passo e diagnóstico de emaranhamento).
5. **Fase 5 — Configuração Unificada (sem wizard artificial), Galeria de Experimentos e Nova Ajuda Contextual:**
   - Novo formulário contínuo intuitivo de simulação, fichas ricas para os 12 experimentos com execução em 1 clique, popovers de ajuda contextual aprofundada por parâmetro e nova Central de Aprendizado.
6. **Fase 6 — Estudos, ZNE, Comparações, Histórico e Validação Completa:**
   - Refinamento das telas de pesquisa/histórico, renomeação de `"Referência"`, bateria de capturas em múltiplas resoluções/temas/escalas e validação completa com `pytest`.
