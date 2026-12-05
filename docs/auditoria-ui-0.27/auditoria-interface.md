# Auditoria completa da interface — Entrela 0.27.0

Data: 05/12/2026 · Branch: `evolucao_entrela` · Escopo: **somente diagnóstico e plano**. Nenhum código da aplicação, algoritmo, modelo físico ou dado científico foi alterado. Este arquivo e as capturas em [`capturas/`](capturas) são as únicas adições.

## 0. Método, evidências e limites

**Como a análise foi feita**

| Atividade | Resultado |
|---|---|
| Leitura do código (`gui/`, `core/`, `data/`, `scripts/`, `docs/`) | 198 arquivos `.py`, ≈33,5 mil linhas. `gui/` concentra a interface. |
| Execução real da aplicação (Qt *offscreen*, repositório e preferências temporários) | 48 capturas (3 temas × 16 destinos) a 1440×900 e 15 capturas a 1024×768 / fonte 15 px, geradas por `scripts/preview_interface.py`. Instância criada e medida diretamente. |
| Medições | Construção da `MainWindow`, contagem de widgets, memória, tamanho de funções (AST), contraste WCAG calculado das cores. |
| Testes existentes | 700 testes passaram (seção 12). |
| Contagens e referências de uso | `grep`/AST em todo o repositório. |

**Rótulos usados em todo o documento**

- **[C] Comprovado** — observado em captura, medição ou leitura direta do código (cita arquivo/linha).
- **[H] Hipótese** — plausível, mas exige medição ou teste com usuários.
- **[S] Sugestão** — melhoria proposta, sem defeito comprovado.

**Limites honestos desta auditoria**

1. O ambiente é Linux sem tela física. Usei captura *offscreen* do Qt. **Não percorri os fluxos clicando como usuário humano** nem validei Windows nativo, DPI real, toque, projetor ou leitor de tela. Os fluxos da seção 3 foram reconstruídos a partir do código (sinais e controladores) e das capturas; contagens de cliques são **estimativas**.
2. Não executei simulações longas pela interface nem medi tempo de resposta em circuitos de 6 qubits com 200 portas. Itens de desempenho de execução são **[H]**.
3. As telas foram capturadas em estado "com um experimento Bell ideal". Estados de erro, execução em andamento, ruído térmico e resultado ZNE com dados não foram fotografados; foram analisados por código.
4. Quando a captura mostra o botão “Projetos” com contorno no topo, não consegui distinguir com certeza foco inicial de teclado de estado de seleção (ver V-07).

### 0.3 Estado dos testes

A suíte tem 64 arquivos em `tests/`. Resultado: **700 passed em 21 min 48 s** (seção 12).

---

# 1. Diagnóstico geral

## 1.1 O que o Entrela é hoje (confirmado no código)

Aplicativo PySide6 com motor Qiskit/Aer em `core/`, persistência em `data/` e interface em `gui/`. Funcionalidades **existentes e verificadas** (todas aparecem em páginas reais):

- Projetos, rascunhos persistentes por projeto/experimento, retomada, caderno (anotações, evidências, relatório).
- Biblioteca: 12 exemplos, modelos pessoais, biblioteca de circuitos, tutorial de Bell com 7 etapas.
- Configuração por Hamiltoniano (Ising, Heisenberg, XY, XXZ, Custom; 1–6 qubits; Trotter ordem 2/4, até 200 passos; até 1 000 000 shots) — `core/types.py`.
- Editor de circuitos com portas, desfazer/refazer, copiar/colar, inspetor, importação/exportação (incl. SVG), biblioteca de revisões.
- Ruído despolarizante e térmico (`core/noise.py`); ZNE de um observável Z (`gui/pages/mitigation.py`).
- Resultados: fidelidade, pureza, energia, contagens, evolução, estado global, dados, interpretação, reprodutibilidade.
- Esfera de Bloch 3D própria (`gui/widgets/bloch_canvas.py`), com câmera, snapshots, reprodução e exportação.
- Estudos (8 tipos em `AnalysisWorker`), comparação de duas execuções, histórico, documentação/relatórios PDF/ZIP, backup do espaço de trabalho.
- Três temas (Grafite, Claro, Azul Entrela), tamanho de fonte, densidade, modo de apresentação, paleta de comandos.

**Confirmado:** entropia (global e por partição) e negatividade existem em `core/state_inspection.py` e são exibidas pelo `StateInspector` (`gui/widgets/state_inspector.py`, aba “Estado global”). Não são painéis independentes: aparecem como texto resumido (“Pureza de A … · Entropia …”), o que é um ponto de melhoria (seção 6.4/R-02).

## 1.2 Pontos fortes (comprovados)

1. **Modelo de dados limpo e imutável.** `ExperimentConfig`/`SystemConfig`/`NoiseConfig` são `dataclass(frozen=True)` com validação central — `core/types.py`. Isso permite redesenhar a interface sem tocar na ciência.
2. **Separação razoável core/data/gui.** Nenhuma chamada ao simulador feita diretamente em widgets de execução: a simulação roda em `QThread` (`gui/workers/*.py`). Importações de `core.figures` na GUI são só de desenho.
3. **Rastreabilidade científica na interface:** legenda de fidelidade com referência explícita (“mesmo circuito Suzuki–Trotter sem ruído”), semente efetiva, avisos de que ZNE “não garante melhora” (`mitigation.py:89`), contagens tratadas como amostras. Esse rigor é raro e deve ser preservado.
4. **Boa cobertura de testes de interface** (64 arquivos, vários dedicados a foco, acessibilidade, navegação, recuperação).
5. **Tipografia IBM Plex Sans embarcada** (`gui/assets/fonts`), com fallback.
6. **Preocupações de robustez de produto já presentes:** rascunho protegido, backup, confirmação de resultado não salvo, diálogos de recuperação.
7. **Adaptação responsiva parcial funcional:** a 1024×768 a coluna “Revisão do protocolo” vira abas (captura `1024x768-simulacao.png`).

## 1.3 Problemas centrais (resumo)

| # | Diagnóstico | Evidência |
|---|---|---|
| D1 | **A arquitetura de navegação é a maior fonte de confusão.** Três camadas concorrentes (barra superior, abas Preparar/Observar/Comparar, abas internas) mais um menu “Ferramentas” que duplica destinos, e a barra lateral existente está desativada. | `main_window.py:216-219`, `topbar.py:84-93`, `navigation.py` |
| D2 | **Identidade visual declarada ≠ implementada.** A paleta citada no pedido (`#080C12`…) existe só em documentos; o código usa cinzas/azuis herdados de um sistema “Carbon” e um tema “Azul Entrela” sobreposto. | seção 4.1 |
| D3 | **Telas cortam ou escondem informação científica** (revisão do protocolo truncada, inspetor do editor truncado, comparação com seletores cortados). | capturas |
| D4 | **Aproveitamento do espaço é irregular:** áreas enormes vazias (Bloch, Estudos, Evidências, Preferências) ao lado de áreas espremidas (editor, configuração). | capturas |
| D5 | **Dívida técnica concentrada:** `MainWindow` com 2 186 linhas e ≈ 130 métodos; `CircuitEditor.__init__` com 562 linhas; `build_qss` com 468 linhas; código morto. | seção 5 |
| D6 | **Estilos em três gerações coexistem** (QSS legado não usado, QSS atual em dois arquivos, `setStyleSheet` pontual). | seção 5.2 |
| D7 | **Apenas um trabalho em segundo plano por vez, globalmente**, e a janela inteira passa a “ocupada”. | `main_window.py:771,780-808` |
| D8 | **Acessibilidade/teclado parcial:** só 5 atalhos globais, sem atalhos de navegação. | seção 4.4 |

---

# 2. Inventário de telas e funcionalidades

A navegação real (código: `gui/navigation.py`, `controllers/navigation.py`, `main_window.py:_build_ui`):

```mermaid
flowchart TD
    TB["Barra superior: Projetos | Biblioteca | Aprender | Buscar | Preferências"]
    TB --> P["Projetos (dashboard)"]
    TB --> B["Biblioteca (catalog)"]
    TB --> A["Aprender (docs)"]
    TB --> S["Preferências (settings)"]
    P -->|Criar experimento| WS["Laboratório - ExperimentWorkspace"]
    WS --> PREP["Preparar: Hamiltoniano ou Circuito"]
    WS --> OBS["Observar: 7 vistas (gráficos, Bloch, circuito executado, dados, interpretação, origem, matriz)"]
    WS --> CMP["Comparar"]
    P -->|Ferramentas| T["Estudos, ZNE, Comparar, Histórico, Anotações, Relatórios, Configurações salvas"]
    T --> SEC["SectionWorkspace: Investigação / Registros / Aprendizado"]
    P --> NB["Caderno do projeto: Anotações, Evidências, Relatório"]
    B --> BX["Exemplos | Modelos e circuitos"]
```

Diagrama de camadas de widgets (como a hierarquia aparece ao usuário em “Observar execução”):

```mermaid
flowchart LR
    L1["1. Barra superior global"] --> L2["2. Breadcrumb"] --> L3["3. Título + Preparar/Observar/Comparar + Ferramentas + Ajuda"] --> L4["4. Abas da vista (Medições, Evolução, Bloch…)"] --> L5["5. Seletor Escolher execução + subtítulo"] --> L6["6. Conteúdo"]
```

Seis níveis de cabeçalho antes do conteúdo. Em 1440×900 o conteúdo começa em ≈ y = 240 px de 900 (27 %).

## 2.1 Inventário por tela

Legenda de problemas: **[C]/[H]/[S]** como na seção 0.

### T1. Projetos (`gui/pages/dashboard.py`, `controllers/projects.py`) — captura `1440x900-dashboard.png`
- **Finalidade:** ponto de entrada; retomada de trabalho.
- **Acesso:** abertura do app; botão “Projetos”.
- **Funções:** Criar projeto, Novo experimento (menu), lista “Suas investigações”, “Retomar trabalho”, execuções recentes, abrir caderno, primeiro experimento (exemplo, tutorial, histórico).
- **Depende de:** `ProjectController`, `ExperimentRepository`, `data/projects.py`, `data/drafts.py`.
- **Problemas:**
  - [C] Título “Projetos” aparece três vezes (botão superior, breadcrumb, título).
  - [C] O texto “Comece uma investigação” e o botão “Criar experimento” são grandes e genéricos; “Seu primeiro experimento” continua visível mesmo para quem já tem execuções e ocupa a parte inferior com três botões de largura total.
  - [C] Lista “Suas investigações” trunca descrições (“Execuções e rascunhos ainda não …”), e não mostra data, quantidade de execuções, última fidelidade ou estado.
  - [C] Muito espaço vazio na coluna esquerda.
  - [C] Pelo código (`navigation.py:105`) o menu “Ferramentas” só aparece no dashboard em alguns contextos; nas capturas ele aparece em quase todas as telas — comportamento a confirmar (H).
- **Redesenho:** ver 8.2.

### T2. Preparar → Hamiltoniano (`pages/simulation.py`, `panels/config_panel.py`)
- **Acesso:** Novo experimento; aba “Preparar”.
- **Funções:** nome e descrição, modo **Passo a passo / Todos os parâmetros**, seções Sistema, Hamiltoniano, Evolução, Ruído, Execução; prévia ideal da preparação (circuito); painel “Revisão do protocolo”; execução fixa na base (`Cancelar` / `Executar simulação`); “Configurações salvas”, “Exemplos”.
- **Problemas:**
  - [C] “Revisão do protocolo” tem textos cortados à direita em 1440×900 (“Ising · 2 qubits · J=0, h:”, “O que esperar desta configura”).
  - [C] Prévia de circuito é cortada por uma barra de rolagem interna; há rolagem dentro de painel dentro de página.
  - [C] A mesma ideia “Parâmetros” aparece como título do painel e como rótulo do seletor de modo.
  - [C] Em 1024×768 o formulário útil ocupa ≈ 280 px de altura; o resto é cabeçalho e rodapé.
  - [C] O campo de nome, em fonte grande de baixa afordância, parece um título e não um campo editável.
  - [C] Seções “Ruído” e “Execução” precisam de várias etapas “Próxima etapa” — no modo guiado a pessoa percorre 5 seções antes de executar, embora a configuração já seja válida e o botão Executar esteja ativo desde o início.
- **Redesenho:** ver 8.4.

### T3. Preparar → Editor de circuitos (`widgets/circuit_editor.py`, `circuit_canvas.py`, `circuit_inspector.py`, `circuit_page`) — `1440x900-circuit.png`
- **Funções:** nome, salvar revisão, biblioteca, qubits, desfazer/refazer, menus Arquivo/Editar, zoom, “Avançado”, “Como criar”, Inspetor, Resultados; paleta de portas (4 categorias, busca), abas Desenho/Operações; painel Porta/Execução; resultado da execução embutido; barra inferior Executar/Cancelar; copiar/colar/recortar/selecionar tudo; reordenar arrastando; ≤ 200 portas.
- **Problemas:**
  - [C] **A área do circuito é a menor região útil.** Em 1440×900 o desenho ocupa ≈ 300 px de altura; metade da coluna central é “Resultado da execução”, vazio até a primeira execução.
  - [C] **Duas fileiras de controles soltos** (11 itens) acima do canvas, sem agrupamento visual: “Salvar revisão”, “Biblioteca”, “Rascunho independente”, qubits, undo, redo, Arquivo, Editar, Zoom, Avançado, Como criar, Inspetor, Resultados.
  - [C] **Paleta mostra ≈ 5 portas de ≈ 20** sem rolagem evidente; botões grandes (2 colunas), cada um com símbolo + nome.
  - [C] **Não há arrastar-e-soltar da paleta para o fio.** Adicionar porta é por clique no botão (`_add`) e depois escolha de qubits no inspetor; a única operação de arrastar existente reordena portas (`GateItem` com `ItemIsMovable`, `circuit_editor._reorder`). Verifiquei `grep` por `Drop`/`drag`: sem *drop events* no editor.
  - [C] Inspetor com texto de ajuda truncado (“…também aceita decimais…”).
  - [C] Canvas usa `"Segoe UI"` fixo (`circuit_canvas.py:116,123,226` e outros), não a fonte do aplicativo (IBM Plex Sans); em Linux/macOS cai em fonte diferente.
  - [C] `LEFT, TOP, WIRE, COLUMN = 110, 80, 68, 100` constantes de pixel sem tratar DPI/zoom do tema (o zoom existe).
  - [C] Cores do desenho vêm de `PALETTE` global mutável (ver 5.2).
  - [H] Não há seleção por retângulo (*rubber band*) no canvas; seleção múltipla é Ctrl+clique (texto de ajuda na barra inferior).
  - [H] Navegação em circuitos de 200 portas depende de zoom e rolagem; sem minimapa, sem agrupamento.
- **Veredito estrutural:** **reconstruir o layout** (não o motor de documento): o `CircuitDocument`, o `QUndoStack` e o modelo de operações são sólidos; a casca (`CircuitEditor.__init__` com 562 linhas) é o problema.

### T4. Observar → Medições/Resultados (`pages/results.py`, `tabs/results_tab.py`) — `1440x900-resultados.png`
- **Funções:** métricas (Fidelidade, Pureza global, Energia), seletor de gráfico (Contagens etc.), exportar, reexecutar, editar configuração, salvar execução; abas Medições, Evolução, Bloch, Estado global, Dados.
- **Problemas:**
  - [C] Métricas formatadas como “1” e “0” (sem casas, sem unidade, sem incerteza); em uma tela científica a precisão numérica deveria ser visível (“1,0000”, “± …”).
  - [C] Três métricas apenas na faixa principal; o texto explicativo vem como linha avulsa abaixo (“Referência da fidelidade: …”), longe do número.
  - [C] Gráfico de contagens: barras sem valores, sem probabilidade, sem barra de erro de amostragem; legenda sobre as barras.
  - [C] Linha com 4 botões (`Reexecutar configuração registrada`, `Execução salva`, `Editar configuração`, `Exportar`) com pesos visuais iguais; “Execução salva” parece botão, mas é indicador de estado.
  - [C] Rótulo "Escolher execução" e o subtítulo da execução ficam em linha própria, entre as abas e o conteúdo.
  - [C] Texto "Dados da execução selecionada" repete informação da linha seguinte.

### T5. Observar → Estados quânticos / Bloch (`pages/bloch.py`, `bloch_canvas.py`, `bloch_controls.py`, `state_inspector.py`) — `1440x900-bloch.png`
- **Funções:** esferas 3D por qubit, seleção por clique, câmera, enquadrar, animação por snapshots, comparação com circuito ideal, trajetória, eixos, métricas, inspetor, ampliar visualização, exportação PNG/SVG/PDF.
- **Problemas:**
  - [C] **Duas esferas pequenas (≈ 150 px) em uma área de ≈ 700 × 380 px.** O enquadramento não ocupa o espaço, apesar de existir a ferramenta “Enquadrar cena”.
  - [C] A legenda “Simulado / Circuito ideal” sobrepõe o canto da cena e tem linhas muito próximas.
  - [C] Painel de controles à direita tem grande vazio e *checkboxes* azul-claros preenchidos (parecem sempre marcados) com baixo contraste de marca.
  - [C] Seletores “Esfera de Bloch” e “Todos os qubits” como combos de largura total, e depois outro “Câmera e visualização”: três combos para conceitos diferentes.
  - [C] A barra de transporte (Reproduzir, Reiniciar, Anterior, Próximo, Ampliar, Inspetor, Velocidade, Repetir) mistura ações de reprodução e de layout.
  - [C] O texto de instrução “Clique numa esfera para selecionar” fica separado da cena; não há valores numéricos (x, y, z, pureza) à vista até clicar.
  - [C] Em `bloch.py:790` há `setStyleSheet` local com cores próprias.

### T6. Estudos e varreduras (`pages/analysis.py`, 718 linhas) — `1440x900-analysis.png`
- **Funções:** 8 tipos de estudo, escolha de pergunta científica, protocolo (salvar/carregar), execução, resultados, planejamento, exportar análise/figura, reproduzir análise.
- **Problemas:**
  - [C] Título e subtítulo ocupam uma coluna estreita (subtítulo quebra em 2 linhas) enquanto os botões da página ficam isolados à direita; **o conteúdo começa em y ≈ 230**.
  - [C] Hierarquia confusa: seletor “Resultados salvos desta execução” → abas “Configurar estudo / Resultados / Planejamento” → combo “Evolução e precisão” → lista de 3 estudos → descrição. Os 8 estudos estão distribuídos em categorias, mas só 3 aparecem sob o primeiro grupo.
  - [C] Ao escolher um estudo, o painel direito mostra só uma descrição; os parâmetros do estudo ficam em outra etapa e a barra inferior diz “Configuração disponível”.
  - [C] A coluna esquerda tem altura grande e vazia.
  - [C] `AnalysisPage.__init__` tem 228 linhas.

### T7. Mitigação ZNE (`pages/mitigation.py`) — `1440x900-mitigation.png`
- **Problemas:**
  - [C] Formulário de 3 campos com controles de **≈ 1 160 px de largura** (rótulo à esquerda, campo esticado): distância visual rótulo-campo muito grande.
  - [C] Estado vazio: tabela com cabeçalho e linhas vazias + gráfico com eixo 0–1 sem mensagem. Não diz “execute o ZNE para ver resultados”.
  - [C] Botão “Executar ZNE” em largura total, igual ao padrão de “Experimentar — criar cópia”, sem relação com gravidade da ação.
  - [C] Cabeçalho “(Z) observado” sem unidades/contexto (pode ser truncamento de ⟨Z⟩; **[H]**).
  - [S] ZNE cobre um único observável Z com fatores 1/3/5 (documentado em `docs/interface-0.27.md`). A interface deveria explicitar esse escopo ao lado do botão.

### T8. Comparar execuções (`pages/comparison.py`, 504 linhas) — `1440x900-comparison.png`
- **Problemas:**
  - [C] Seletores A/B truncados (“Bell · referência ide”) — o usuário não distingue duas execuções com nomes parecidos.
  - [C] Estado vazio mostra gráfico em branco com eixos 0–1 e a mensagem “Selecione dois registros diferentes” sem destaque.
  - [C] Dois botões largos (“Carregar estados e curvas”, “Documentar comparação”) com a mesma ênfase; o primeiro é requisito para ver os gráficos, o segundo é pós-análise.
  - [C] Seis abas (Distribuições, Curvas, Bloch, Configuração, ZNE, Métricas), sendo “Configuração” a que explica **o que mudou** entre A e B — deveria ser o primeiro elemento, não a quarta aba.
  - [C] Critério “Comparação controlada · m…” truncado.

### T9. Histórico (`pages/history.py`) — `1440x900-historico.png`
- **Funções:** busca, filtro por estado, colunas configuráveis, tabela (Experimento, Data/fuso, Fidelidade, Estado, Ação), detalhe com abas Resumo/Resultados/Circuito/Metadados, “Comparar selecionados”.
- **Problemas:**
  - [C] Data exibida com “+0000” e formato `05/12/2026 15:45 +0000` — técnico e largo.
  - [C] Coluna “Fidelidade” mostra “1” (sem formatação) e “Ação” é só um ícone de olho sem rótulo textual.
  - [C] No detalhe, controles de circuito (Porta, Trecho, Zoom, Ajustar, Ângulos) ficam soltos; o texto do inspetor aparece sem moldura ao lado do desenho.
  - [C] Barra de rolagem vertical externa **e** interna no detalhe.
  - [C] Quatro botões de ação do detalhe (Usar configuração, Abrir resultados, Editar identificação, Ampliar detalhes) com mesmo peso.

### T10. Biblioteca (`pages/catalog.py`, `examples.py`, `library.py`) — `1440x900-catalog.png`
- **Problemas:** [C] Lista simples de 12 exemplos sem miniatura nem tempo estimado, com nível como texto; [C] painel de detalhes tem espaço vazio no topo; [C] “1 qubits” (concordância); [C] tutorial de Bell isolado como botão no canto.
- **Pontos positivos:** [C] Descrição com objetivo e resultado esperado; [C] prévia do circuito.

### T11. Caderno do projeto (`pages/notebook.py`, `documentation.py`) — `1440x900-notebook.png`
- **Problemas:** [C] Tabela “Evidências” com coluna **“Referência no TCC”**: rótulo específico de um trabalho acadêmico no produto geral; [C] colunas com larguras desiguais e muito espaço vazio; [C] ação principal “Exportar ou gerar relatório…” ambígua; [C] “Fontes:” solto sem hierarquia.

### T12. Aprender → Conceitos e manual (`pages/docs.py`, `core/documentation.py`, `gui/manual.py`) — captura `azulado-docs.png`
- **Problemas:** [C] Parágrafos longos e densos em um único bloco; [C] o manual **menciona “O menu lateral mantém os acessos diretos”**, mas a barra lateral está oculta (`main_window.py:216-219` `self.sidebar.hide()`): **documentação em desacordo com a interface**; [C] lista de conceitos mostra categoria em linha dupla, sem agrupamento.

### T13. Preferências (`pages/settings.py`, `controllers/appearance.py`) — `1440x900-preferencias.png`
- **Funções:** Aparência (tema, destaque, tamanho de texto, densidade, apresentação), Acessibilidade, Execução e avisos, Exportação, Dados e backup; prévia da aparência.
- **Problemas:** [C] Altura do cabeçalho muda (130 px aqui vs 140 px nas demais páginas) — o título “salta” ao navegar; [C] “Ferramentas” aparece em Preferências, onde não faz sentido; [C] muito espaço vazio; [C] a prévia da aparência é um botão “Executar simulação” **funcional ou não?** — aparenta ser ativo mas está dentro de prévia (**[H]** precisa de teste).
- **Ponto forte:** [C] controle de fonte 11–24 px e densidade.

### T14. Diálogos e janelas secundárias
- `ConfigurationsDialog` (configurações salvas), diálogo de exportação, `QMessageBox` (37 ocorrências no código) para confirmações, seletores de arquivo, `CommandPalette` (Buscar), `QDockWidget` “Ajuda contextual” e “Aprender fazendo · Bell”, `JobMonitor` (barra de progresso inferior), `SplashScreen` (381 linhas, estilos próprios).
- **Problemas:** [C] `QMessageBox` nativo (estilo do sistema) em um app com tema próprio — estilo e botões em inglês dependendo do idioma do sistema (**[H]**); [C] diálogos de confirmação reproduzem o mesmo trecho em ≥ 4 lugares (`main_window.py:613,1002,1022,1315,1350`); [C] `CommandPalette` tem apenas 43 linhas e lista de comandos montada em `_open_commands` (≈ 40 linhas) dentro de `MainWindow`.

---

# 3. Fluxos do usuário

Contagens são **estimativas** a partir de capturas/sinais (limite 0.1).

| Fluxo | Passos estimados | Observações |
|---|---|---|
| **F1. Abrir e iniciar um projeto** | Criar projeto (1) → nomear → Novo experimento (2) | O botão “Criar experimento” existe em dois lugares na mesma tela. |
| **F2. Executar o primeiro experimento** | Criar experimento (1) → [opcional configurar] → Executar (2). Ao terminar, o app **navega sozinho para Resultados** (`main_window.py:_on_experiment` → `_show_page("results")`). | Bom: automatiza o próximo passo. Ruim: troca de tela sem aviso se o usuário estava editando. |
| **F3. Montar circuito e executar** | Preparar → trocar “Atividade” para Circuito (1–2) → escolher qubits → clicar portas na paleta → ajustar qubits no inspetor (por porta) → Executar. | Sem arrastar-e-soltar. Cada porta ≈ 2–3 interações. Circuito Bell: 2 portas ≈ 6 interações. |
| **F4. Ruído** | Preparar → Seção “Ruído” (passo 4 no modo guiado) → ativar → escolher modelo → parâmetros → Executar | Modelo “Despolarizador/Térmico” com p1/p2 ou T₁/T₂; validação **T₂ ≤ 2T₁** com mensagem clara (`types.py`). Não há pré-visualização do efeito do ruído. |
| **F5. Interpretar resultado** | Resultados: 7 vistas em abas + combos | A explicação (“Interpretar resultado”) está em uma aba, a 4 cliques do número que ela interpreta. |
| **F6. Comparar execuções** | Observar → Comparar (ou Ferramentas → Comparar) → escolher A → B → “Carregar estados e curvas” → ver abas | “Carregar” é um passo manual necessário antes de qualquer gráfico; poderia ser automático quando A/B são válidos. |
| **F7. Estudo (varredura)** | Ferramentas → Estudos → escolher execução de referência → grupo → estudo → configurar → Calcular → aba Resultados | Alcançável só pelo menu Ferramentas (não aparece na navegação principal). |
| **F8. ZNE** | Ferramentas → Mitigação → qubit/ajuste/shots → Executar | Exige execução atual; sem execução a tela não explica. |
| **F9. Exportar** | Resultados → Exportar (menu) / Ferramentas → Relatórios e exportações / Caderno → Relatório | **Três caminhos distintos** para exportar, com nomes diferentes (“Exportar”, “Exportar análise / figura”, “Exportar ou gerar relatório…”). |

**Pergunta central do pedido:** *o app conduz o usuário de forma lógica?* — **Parcialmente.** O fluxo F1→F2 é bom e direto. A partir daí (circuito, estudos, ZNE, comparação, exportação) o usuário precisa **conhecer previamente** onde fica a ferramenta (“Ferramentas”), que “Observar” significa resultados, e que “Comparar” é uma etapa do experimento e também um destino no menu.

---

# 4. Auditoria visual

## 4.1 Identidade e paleta

- [C] **A paleta de referência do pedido não está no código.** `grep` por `080c12`, `111b28`, `F4F2ED`, `4A82C7`, `D59A54`, `9CA8B5` só encontra `#7ec8e3` em **`gui/styles.py`** (arquivo morto, ver 5.3) e menções em `docs/design-produto.md`/`analise-tcc2.md`.
- [C] O tema ativo é `NAVY` em `gui/palettes.py`: `bg #101923`, `bg_elevated #182831`, `primary #88D1E8`. O tema `DARK` herda `Palette()` em `gui/theme.py` (`#161616`, `#262626`, `#393939`, `#78a9ff`, `#0f62fe`, cinzas e azul **do sistema IBM Carbon**). O tema `LIGHT` usa `#0f62fe` e `#f4f4f4` (também Carbon).
- [C] Em outras palavras, **três linguagens visuais** (Carbon neutro, Carbon claro, petróleo-ciano) compartilham uma estrutura de tokens que ainda é a do Carbon (`primary`, `action_bg`, `q1…q6`). O “Azul Entrela” é um *override* parcial do Carbon: `NAVY = {**DARK, ...}`.
- [C] O laranja `#D59A54` do pedido, a cor secundária, **não está em nenhum tema**. Em consequência, a interface é monocromática (ciano sobre petróleo): realce, seleção, ação principal, links e rótulos de gráfico compartilham o mesmo ciano.

### Contraste (calculado, WCAG 2.x)

| Par | Razão | Leitura |
|---|---:|---|
| Texto `#F4F2ED` / fundo `#080C12` (referência) | 17,5 | excelente |
| Texto auxiliar `#9CA8B5` / `#111B28` (referência) | 7,2 | AA e AAA para texto normal |
| Destaque `#7EC8E3` / `#111B28` | 9,3 | excelente |
| Azul `#4A82C7` / `#111B28` | **4,4** | só AA para texto grande; **insuficiente como cor de texto pequeno** |
| Laranja `#D59A54` / `#111B28` | 7,1 | ótimo para avisos/destaque secundário |
| Tema Azul: `text_dim #9FBAC8` / `#182831` | 7,5 | bom |
| Tema Azul: texto escuro `#0b202b` sobre `#88D1E8` (botão primário) | 9,8 | bom |
| **Tema Azul: borda `#304654` / fundo `#101923`** | **1,8** | **bordas quase invisíveis** (WCAG 1.4.11 pede 3:1 para limites de controles) |
| **Tema Azul: borda `#304654` / painel `#182831`** | **1,5** | idem |
| Tema Azul: `border_strong #698c9f` / painel | 4,2 | adequado |
| Tema Claro: borda `#c6c6c6` / branco | 1,7 | insuficiente para delimitar campos |
| Tema Grafite: borda `#454545` / `#262626` | 1,6 | idem |

- [C] Em campos de formulário a borda de repouso usa o token de baixa razão (1,5–1,8), mas **os campos permanecem identificáveis** por preenchimento. O risco real está em **seleção/foco**, que depende apenas de ciano/ciano-escuro.
- [C] O texto de *placeholder* (“Dê um nome à sua investigação”, “Buscar Bell, ruído, Ising…”) é cinza médio de baixo contraste e fonte maior, e parece título.

## 4.2 Tipografia
- [C] IBM Plex Sans (Regular/Medium/SemiBold) embarcada. **Sem itálico** e sem *mono* embarcada: os números científicos usam `"JetBrains Mono"`, `"Cascadia Code"`, `Consolas` (`theme.py:85`, `card.py:73`) — não instaladas por padrão em Linux, onde cai em outra *mono*.
- [C] **Mistura de famílias:** `gui/styles.py` (morto) usa Segoe UI; `circuit_canvas.py` usa Segoe UI em 6 pontos; QSS principal usa IBM Plex.
- [C] Escala tipográfica sem tokens: tamanhos `font-size: 12/13/15px` aparecem literais em `card.py`; o app aplica `scale_fonts(qss)` por regex (`appearance.py:198`) para adaptar o tamanho.
- [C] Títulos de página (≈ 28 px) são desproporcionais em relação ao restante (corpo 14–15 px) e ocupam a linha mais importante da tela com um nome que já aparece no breadcrumb.
- [S] Números científicos (métricas, tabelas) deveriam usar algarismos tabulares e casas decimais fixas.

## 4.3 Hierarquia, espaçamento, cartões

- [C] **Todas as ações têm quase o mesmo peso**: botão “Reexecutar”, “Execução salva”, “Editar configuração”, “Exportar” (T4); botões de largura total em Mitigação/Comparar/Dashboard. Só 1 botão primário por tela é exceção; em várias telas há 2 ou nenhum destacado.
- [C] **Painéis “emoldurados” em todo lugar:** dashboard (3 cartões), simulação (3 painéis), histórico, biblioteca. Em T1 e T10 o conteúdo está em cartões aninhados (cartão → cartão → lista), reproduzindo o padrão “dashboard genérico” que o pedido quer evitar.
- [C] Cabeçalho de página com altura variável (130 vs 140 px) e margens diferentes: conteúdo de Preferências começa 10 px acima do resto.
- [C] Margens horizontais inconsistentes: T1 usa 24 px; T4 usa 16–24 px; T10 usa 48 px; cabeçalho 32 px (`pages/base.py:header_layout.setContentsMargins(32, 24, 32, 16)`), mas a barra de título real usa 20 px.
- [C] A barra de status do rodapé mostra **“Rascunhos protegidos”** com contraste e tamanho muito baixos; é um estado importante (proteção contra perda) apresentado como texto residual.

## 4.4 Componentes, estados e acessibilidade

| Componente | Observação | Evidência |
|---|---|---|
| Botões | `PrimaryButton`/`SecondaryButton`/`GhostButton` existem (`widgets/button.py`, 52 linhas) mas muitos botões são `QPushButton` com `setObjectName` e QSS. `Breadcrumb`, `ConfigStep` e `ProjectCard` têm estilos próprios no QSS. | `design_system.py` |
| Campos | `ScientificSpinBox` existe (35 linhas) e é usado em parte dos campos. Sem unidade/escala visual (ex.: T₁ em µs, tempos em ns) na própria caixa. | `scientific_input.py` |
| Checkbox | Estado marcado ciano-claro cheio sem ícone de “check” (T5): pouca distinção entre marcado/desmarcado; **[H]** confirmar com captura de estados. | captura Bloch |
| Combos | Largura total como padrão; truncam (T8). | capturas |
| Abas | Três estilos diferentes: sublinhado (`ObservationTabs`), “pílulas” preenchidas (Preparar/Observar/Comparar), abas retangulares com fundo (Biblioteca, Caderno, Estudos). | capturas |
| Tabelas | `configure_table` / `data_table.py` centralizam; formatos de número/data não. | `main_window.py:154` |
| Tooltips | Presentes e informativos nas portas (`GateItem`). | `circuit_canvas.py:45` |
| Foco | `QPushButton#Breadcrumb:focus` com borda de 2 px; tema define foco em vários seletores. Há testes (`test_recovery_and_focus.py`, `test_circuit_accessibility.py`). | seção 1.2 |
| Nomes acessíveis | `setAccessibleName/Description`: **136 ocorrências** — bom indício de cuidado. | grep |
| Atalhos | 5 globais (Ctrl+N, Ctrl+O, Ctrl+Enter, F1, F11) + editor de circuitos (undo/redo/copiar/colar/recortar). **Nenhum atalho de navegação** (ex.: Ctrl+1/2/3, Ctrl+K para busca). | `main_window.py:404-410` |
| Estados de carregamento | `JobMonitor` + `status.set_running` + botões “Executando…”. Consistentes, mas **um só trabalho**. | `main_window.py:780-824` |
| Estados vazios | Mitigação e Comparação mostram eixos vazios 0–1; Evidências mostra tabela vazia grande. Sem ilustração/orientação. | capturas |
| Erros | `_on_error` + `QMessageBox` + `status.set_error`. Diálogos nativos fora do tema. | `main_window.py:1091` |
| Movimento | `entrelaReduceMotion` respeitado por `QSettings` (bom). | `gui/application.py` |

---

# 5. Auditoria técnica

## 5.1 Estrutura e responsabilidades

```mermaid
flowchart TD
    app.py --> gui.application
    gui.application --> MainWindow
    MainWindow --> Topbar
    MainWindow --> Pages["~16 páginas instanciadas ao iniciar"]
    MainWindow --> Controllers["Controllers: drafts, projects, layout, appearance, navigation, workspace_backup"]
    MainWindow --> Workers["QThread workers (8)"]
    Workers --> core
    MainWindow --> data["data: repository, projects, drafts, backup"]
    Pages --> core
```

- [C] **`MainWindow`: 2 186 linhas, ≈ 135 métodos.** Concentra: execução de simulações, mitigação, análise, comparação, exportação, importação, autosave, tutorial, modelos, anotações, preferências, câmera do Bloch, protocolos, relatórios e confirmações. Exemplo de acoplamento: `_start_worker` (`main_window.py:780-824`) liga o mesmo `progress` a **quatro** barras de páginas diferentes, chama `set_running(True)` em **oito** páginas e acessa `page_simulation.status._progress` (atributo privado).
- [C] **Construção em duas fases com guardas de existência:** `hasattr(self, 'projects')` em **≈ 25 pontos** de `main_window.py` (ex.: linhas 428, 641, 781, 844, 860, 901, 1236…) porque `ProjectController` é criado *depois* de `_wire_signals` (`:180`). É um indício de dependência circular tratada com *workaround*.
- [C] **Funções gigantes** (AST, ≥ 80 linhas): `CircuitEditor.__init__` 562, `build_qss` 468, `SimulationPage._build` 244, `BlochPage.__init__` 237, `AnalysisPage.__init__` 228, `ConfigPanel.__init__` 212, `BlochControls.__init__` 163, `HistoryPage.__init__` 162, `LibraryPage.__init__` 160, `ComparisonPage.__init__` 147, `apply_appearance` 144.
- [C] **Ligação por `lambda`:** 16 no `MainWindow`; várias envolvem páginas diferentes (ex.: `main_window.py:186`, `:351`, `:352`). Dificulta teste e desconexão.
- [C] **Conexões repetidas e invertidas:** `page_bloch.frame_changed` conectado em 2 lugares (`:188`, `:363`); botão “Exportar Bloch…” criado em `_wire_signals`, adicionado ao `page_workspace`, **removido** e reinserido no `topbar` (`:383-389`) — gambiarra de layout dentro de “ligar sinais”.
- [C] **Estado compartilhado por atributos soltos do `MainWindow`:** `_current_experiment`, `_pending_parent_id`, `_pending_example_id`, `_pending_circuit_context`, `_reproduction_source`, `_zne_source`, `_running_config`, etc. Sem objeto de sessão ou *store* único; `ProjectController` replica parte (`launch`, `active_id`).
- [C] **Navegação por `is_active`/`ROOT_FOR_PAGE`** (`controllers/navigation.py`) é uma tabela de casos especiais (`catalog`, `examples`, `notebook`, `library`, `documentation`, `simulation`…) com índices de aba literais (`tabs.currentIndex() in (1, 2)`). **Quebra silenciosa se uma aba mudar de posição.**
- [C] **`gui/navigation.py` é um arquivo remendado:** as constantes são definidas e depois **sobrescritas por `update()` no fim do arquivo** (`PAGE_LABELS.update(catalog=…, dashboard="Projetos")`), de modo que `dashboard` aparece como “Início” numa tabela e “Projetos” em outra.
- [C] `Topbar` contém uma lista **literal** do menu Ferramentas (`topbar.py:84-93`) separada de `NAV_ITEMS`/`NAV_GROUPS` — duplicação de arquitetura de informação.
- [C] A barra lateral (`widgets/sidebar.py`, 274 linhas) **é criada e escondida** (`main_window.py:216-219`) mas ainda recebe sinais e é adaptada em `resizeEvent` (`_adaptive_sidebar`, `_toggle_sidebar`). Código vivo para uma interface que não é exibida.

## 5.2 Estilos e design system

- [C] **Fonte de verdade fragmentada:**
  1. `gui/theme.py` — `Palette`, `Spacing`, `Radius`, `build_qss` (555 linhas; `build_qss` com 468).
  2. `gui/design_system.py` — `studio_qss` (132 linhas, concatena outro QSS).
  3. `gui/palettes.py` — três dicionários de tema.
  4. `gui/controllers/appearance.py` — aplica tema/fonte por regex sobre o QSS (`scale_fonts`).
  5. `setStyleSheet` pontuais: `card.py` (4), `splash.py` (5), `bloch.py:790`, `collapsible_box.py` (2, morto), `appearance.py` (2).
- [C] **`PALETTE` é um `@dataclass(frozen=True)` mutado por `object.__setattr__`** (`main_window.py:150-151`, `appearance.py:93`). O `frozen` é contornado; qualquer módulo que fez `from gui.theme import PALETTE` lê valores que mudam em tempo de execução. Funciona, mas é um estado global invisível e impede testes paralelos isolados e múltiplas janelas.
- [C] **Tokens de espaçamento existem (`Spacing`), mas o código usa números literais:** `setContentsMargins(32, 24, 32, 16)` em `pages/base.py`, valores de 20, 24 e 48 px em outras páginas.
- [C] **Há tokens de cor com nomes herdados do Carbon** (`primary_faint == primary_muted`, `text_on_primary == primary_on`, `info == primary`): redundantes.
- [C] **Sem componente de “seção/painel”, “linha de métrica”, “estado vazio”, “barra de ação da página”, “banner de status” e “campo com rótulo”**: cada página reimplementa com `QFrame` + QSS. `card.py` (167 linhas) cobre só parte.
- [C] **Dois widgets “recolhíveis”:** `collapsible.py` (usado) e `collapsible_box.py` (não usado).

## 5.3 Código morto e duplicado (comprovado por `grep`)

| Arquivo | Linhas | Importações |
|---|---:|---|
| `gui/styles.py` | 329 | **0** (QSS legado com Segoe UI e `#7ec8e3`) |
| `gui/widgets/collapsible_box.py` | 82 | **0** |
| `gui/widgets/metric_card.py` | 0 | **0** (arquivo vazio) |
| `gui/widgets/status.py` | 0 | **0** (arquivo vazio) |
| `gui/workers/animation_worker.py` | 6 | **0** |

Total ≈ 417 linhas removíveis sem mudar comportamento (a confirmar com a suíte).

## 5.4 Separação interface × processamento

- [C] Simulação, análise, mitigação, comparação, relatório, documentação, importação de estudo, detalhe de histórico e backup rodam em `QThread` (`gui/workers`).
- [C] **Cancelamento cooperativo:** `isInterruptionRequested` passado ao `core` (`SimulationWorker`, `AnalysisWorker`). Bom.
- [C] **Um único `_current_worker`.** Enquanto qualquer trabalho roda, `_run_simulation`, `_run_mitigation` etc. retornam silenciosamente (`if self._current_worker is not None ... return`, `:771`, `:827`) e **várias páginas passam a `set_running(True)`**. O usuário que clica “Executar” durante outra tarefa **não recebe explicação** nesses retornos. (O botão geralmente aparece desabilitado; confirmar caso a caso — H.)
- [C] **`AnalysisWorker` envia `str(exc)` e `SimulationWorker` envia `f"{type(exc).__name__}: {exc}"`:** formatos de erro diferentes para o usuário.
- [C] **Desenho de figuras Matplotlib feito na thread principal** (`core.figures.draw_*` chamados de `results_tab.py:119,188`, `comparison.py:249,293,348`, `analysis.py:636`, `history.py:371`). Para gráficos pequenos é aceitável; **[H]** gráficos de varredura/mapa de calor com muitos pontos podem causar engasgos — medir.
- [C] **Progresso:** inteiro 0–100 sem fase, sem estimativa e sem mensagem textual (`Signal(int)`); a descrição vem de um dicionário fixo `{Worker: "Simulando circuito…"}` (`main_window.py:809`).

## 5.5 Desempenho e estabilidade (medido)

Medição em Linux, Qt *offscreen*, janela 1440×900:

| Métrica | Valor |
|---|---|
| Construção da `MainWindow` | **2,9 s** (inclui criar todas as páginas e importar Qiskit/Matplotlib) |
| Widgets filhos instanciados na abertura | **2 322** (685 `QWidget`, 374 `QLabel`, 290 `QScrollBar`, 114 `QToolButton`, 77 `QLineEdit`) |
| Memória (RSS máxima) | **≈ 300 MB** logo após abrir, sem executar nada |

- [C] **Todas as páginas são criadas na abertura** (`_build_ui`, `main_window.py:230-283`), inclusive Estudos, ZNE, Comparar, Documentação. [H] Carregamento preguiçoso por página reduziria o tempo de abertura; **medir o ganho antes de prometer**: parte dos 2,9 s é a importação de bibliotecas científicas, que lazy-loading de páginas não elimina.
- [C] Muitos `QTimer` de “reflow” para ajustar layout (`card.py:126`, `results_tab.py:94`, `circuit_editor.py:579,747,833-890`, `circuit_inspector.py:147`, `sidebar.py:267`, `topbar.py`): o layout depende de temporizadores e `resizeEvent` manuais em vez de layouts adaptativos — fonte provável dos textos cortados e das alturas variáveis (**[H]** causa; **[C]** sintoma).
- [C] `FlowLayout` customizado usado em cabeçalhos e barras (78 linhas); em Qt, `heightForWidth` em layouts aninhados é frágil (causa conhecida de saltos de layout). **[H]**.
- [H] Pontos a medir: tempo de `apply_appearance` ao trocar tema/fonte (144 linhas, regex sobre todo o QSS); `set_operations` do canvas com 200 portas (recria todos os itens); redimensionamento com 2 322 widgets.
- [C] Não encontrei vazamento comprovado; **não afirmo** vazamento. Sugiro medir `QObject` count após 50 ciclos de abrir/fechar experimento.

## 5.6 Testes

- [C] 64 arquivos de teste, com foco em conteúdo de texto, foco, navegação, persistência e exportação. Resultado: 700 testes passando (seção 12).
- [H] Pouquíssimos testes validam **geometria** (truncamento, sobreposição, visibilidade mínima). Os cortes observados nas capturas existem apesar da suíte. Sugestão: testes de regressão visual por captura (`QWidget.grab`) com tolerância, e verificação de `sizeHint` vs. `width` para rótulos.

---

# 6. Catálogo de melhorias

Formato: **Problema → Evidência → Impacto → Solução → Benefício → Complexidade / Prioridade → Dependências.** Rótulo [C]/[H]/[S].

## 6.1 Correções visuais

| ID | Problema | Evidência | Impacto | Solução | Compl. / Prior. | Dep. |
|---|---|---|---|---|---|---|
| V-01 | Textos cortados em “Revisão do protocolo” | `1440x900-simulacao.png`; [C] | Parâmetros científicos ilegíveis | Quebra de linha/elipse com tooltip; largura mínima do painel; ou `QSplitter` ajustável | Baixa / **Alta** | — |
| V-02 | Bordas de baixo contraste (1,5–1,8:1) | cálculo seção 4.1; [C] | Limites de controles pouco perceptíveis | Subir `border` a ≥ 3:1 em controles interativos; manter divisores discretos separados | Baixa / **Alta** | Tokens |
| V-03 | Seletores truncados em Comparar | `1440x900-comparison.png`; [C] | Impossível distinguir A/B | Largura flexível, nome + data + id curto; elipse no meio | Baixa / **Alta** | — |
| V-04 | Fonte `Segoe UI` fixa no canvas do circuito | `circuit_canvas.py:116,123,226…`; [C] | Aparência divergente fora do Windows | Usar `QApplication.font()`/token | Baixa / Média | Tipografia |
| V-05 | Cabeçalho de página com altura variável | Preferências vs. demais; [C] | “Salto” ao navegar | Um único `PageHeader` de altura fixa | Baixa / Média | N-02 |
| V-06 | Métricas sem formatação científica | “1”, “0”; [C] | Precisão e incerteza invisíveis | Formatador central (casas, unidade, ±) | Baixa / **Alta** | `gui/formatting.py` |
| V-07 | Foco/seleção do item “Projetos” ambíguo | todas as capturas; **[H]** foco inicial | Possível confusão de estado | Verificar com teclado real; separar *selected* de *focus* | Baixa / Média | — |
| V-08 | Rodapé “Rascunhos protegidos” ilegível | todas; [C] | Estado de segurança escondido | Indicador discreto com ícone + tooltip + “Salvo há …” | Baixa / Média | — |
| V-09 | Data com `+0000` | `historico.png`; [C] | Ruído técnico | Data local relativa (“hoje 15:45”), UTC no tooltip | Baixa / Baixa | — |
| V-10 | “1 qubits” | `catalog.png`; [C] | Erro de concordância | Pluralização central | Baixa / Baixa | — |
| V-11 | Rótulo “Referência no TCC” | `notebook.png`; [C] | Específico demais | Renomear “Referência” (campo livre) | Baixa / Média | **sem alterar dados** |

## 6.2 Melhorias de usabilidade

| ID | Problema | Evidência | Solução | Compl. / Prior. |
|---|---|---|---|---|
| U-01 | Wizard guiado obriga 5 seções, mas “Executar” já está ativo | `1440x900-simulacao.png`; [C] | Resumo executável sempre visível; seções como grupos rolagem única com âncoras; “Avançado” recolhido | Média / **Alta** |
| U-02 | Comparar exige clique em “Carregar estados e curvas” | `comparison.py`; [C] | Carregar automaticamente (já há `ComparisonWorker`) | Baixa / Média |
| U-03 | Aba “Configuração” da comparação (o que mudou) é a 4ª | [C] | Resumo “Diferenças entre A e B” sempre visível acima das abas | Média / **Alta** |
| U-04 | Estados vazios são eixos em branco | Mitigação, Comparar, Evidências; [C] | Componente `EmptyState` com explicação e ação | Baixa / **Alta** |
| U-05 | Três caminhos de exportação com nomes diferentes | seção 3 F9; [C] | Um menu “Exportar” padronizado (dados, figuras, pacote, relatório) | Média / Alta |
| U-06 | ZNE: escopo não explicitado junto ao botão | `mitigation.py`; [C] | Texto “Observável ⟨Z⟩ de 1 qubit, fatores 1, 3 e 5” ao lado do botão | Baixa / Média |
| U-07 | Resultados: interpretação a 4 cliques do número | seção 3 F5; [C] | Frase de leitura ao lado de cada métrica (“F = 1,0000: idêntico ao circuito ideal”) | Média / Alta |
| U-08 | Confirmações com `QMessageBox` nativo | `main_window.py` (5 sítios); [C] | `ConfirmDialog` do design system (mesmo texto, botões consistentes) | Baixa / Média |
| U-09 | Execução simultânea silenciosamente bloqueada | `main_window.py:771,827`; [C] | Mensagem “Aguarde: <tarefa em andamento>” e opção de enfileirar | Média / Média |
| U-10 | Troca de tela automática ao fim da execução | `_on_experiment`; [C] | Manter (bom), mas respeitar “o usuário já saiu da página” e mostrar notificação | Baixa / Média |

## 6.3 Reorganização de telas

| ID | Tela | Mudança | Compl. / Prior. |
|---|---|---|---|
| R-01 | Editor de circuitos | Canvas ocupa a maior parte; paleta recolhível; “Resultado” vira painel inferior recolhível; ações em barra única agrupada | Alta / **Crítica** |
| R-02 | Bloch | Cena ocupa a área; controles em painel lateral com seções; valores numéricos do qubit selecionado sempre visíveis | Média / Alta |
| R-03 | Estudos | Fluxo de 3 passos explícito (Pergunta → Parâmetros → Resultado); lista com os 8 estudos visíveis | Média / Alta |
| R-04 | Histórico | Tabela + detalhe com *splitter*; coluna “Ação” com rótulo; detalhe de circuito reutiliza o inspetor do editor | Média / Média |
| R-05 | Dashboard | “Retomar” primeiro; cartões só para projetos; “primeiro experimento” só quando não há execuções | Média / Alta |
| R-06 | Preferências | Remover “Ferramentas”; usar largura total; prévia fiel | Baixa / Baixa |
| R-07 | Mitigação | Formulário em duas colunas compacto; resultados à direita | Baixa / Média |

## 6.4 Navegação

| ID | Problema | Solução | Compl. / Prior. |
|---|---|---|---|
| N-01 | Seis níveis de cabeçalho | Máx. 3: **barra do app**, **cabeçalho do contexto** (projeto › execução + estado), **abas do contexto** | Alta / **Crítica** |
| N-02 | `Ferramentas` duplica destinos | Substituir por navegação persistente por **áreas de trabalho** (ver 8.1) | Alta / **Crítica** |
| N-03 | Mesma função com 2–3 nomes (`Comparar`, `Comparar execuções`, `Comparações`; `Histórico`, `Registros`, `Execuções salvas`) | Dicionário único de rótulos em `navigation.py` | Baixa / **Alta** |
| N-04 | Manual cita barra lateral oculta | Atualizar texto **ou** reintroduzir navegação lateral | Baixa / Alta |
| N-05 | Sem atalhos de navegação | Ctrl+K (buscar), Ctrl+1…5 (áreas), Alt+setas (histórico de telas) | Baixa / Média |

## 6.5 Novos componentes (design system)

`PageHeader`, `ActionBar`, `Section`, `MetricRow/MetricStrip` (valor + incerteza + referência), `EmptyState`, `StatusBanner` (info/aviso/erro/sucesso), `ConfirmDialog`, `FormRow` (rótulo + campo + unidade + ajuda), `TabStrip` (um só estilo), `Toast`, `ScientificTable` (formato numérico e cópia), `PlotFrame` (título, legenda, exportar, estado vazio). Prioridade **Alta** (base da Etapa 1/2).

## 6.6 Refatoração de código

| ID | Problema | Solução | Compl. / Prior. |
|---|---|---|---|
| T-01 | `MainWindow` 2 186 linhas | Extrair `JobCoordinator` (execução/progresso/cancelamento), `SessionState` (experimento atual, pendências), `ExportController`, `PreferencesController`, `ProtocolController`, `CommandRegistry` | Alta / **Alta** |
| T-02 | `hasattr(self,'projects')` | Criar controllers antes de ligar sinais; injeção explícita | Média / Alta |
| T-03 | `CircuitEditor.__init__` 562 linhas | Dividir em `GatePalette`, `CircuitToolbar`, `OperationList`, `GateInspectorPanel`, `RunPanel`; sinais claros | Alta / Alta |
| T-04 | `build_qss` 468 linhas e QSS espalhado | Gerar QSS de tokens + componentes por módulo; testes de snapshot de QSS | Alta / Alta |
| T-05 | `PALETTE` mutado com `object.__setattr__` | `ThemeManager` com sinal `changed`; widgets leem o tema atual por *provider* | Média / Média |
| T-06 | Código morto (417 linhas) | Remover após rodar a suíte | Baixa / Média |
| T-07 | Tabela de navegação com índices literais | `NavigationRegistry` com rotas (`id`, rótulo, widget, aba) | Média / Alta |
| T-08 | Erros em formatos distintos | `WorkerError` com tipo, mensagem para usuário e detalhe técnico | Baixa / Média |
| T-09 | `lambda` em sinais | Slots nomeados | Baixa / Baixa |

## 6.7 Desempenho (**todos [H] até medir**)

P-01 páginas lazy; P-02 desenhar figuras de varredura fora da UI (ou *downsampling*); P-03 `set_operations` incremental no canvas; P-04 reduzir temporizadores de *reflow* ao migrar para layouts adaptativos; P-05 cache de figuras por (execução, vista). **Pré-requisito:** harness de medição (tempo de abertura, tempo de troca de página, memória após N ciclos).

## 6.8 Acessibilidade

A-01 bordas ≥ 3:1 (V-02); A-02 texto azul `#4A82C7` só ≥ 18 px; A-03 estados com **ícone+texto**, não só cor (Bloch/checkboxes/legenda); A-04 ordem de tabulação documentada por tela e teste; A-05 atalhos (N-05); A-06 `AccessibleName` em cada botão de ícone (ex.: “Ação” olho no histórico); A-07 contraste dos gráficos (cores `q1…q6` não auditadas — **[H]**); A-08 *reduced motion* já existe — manter.

## 6.9 Fluxos de trabalho / recursos de valor

- **W-01 Barra de estado do experimento** persistente: `Rascunho → Executando → Concluído → Salvo`, com ação primária contextual (“Executar”, “Ver resultados”, “Comparar”).
- **W-02 Histórico de execuções por circuito** (linha do tempo de variações).
- **W-03 “Comparar com a anterior”** em Resultados (atalho a U-02/U-03).
- **W-04 Estimativa de custo** (qubits × passos × shots) antes de executar — apenas informativa; **sem alterar a ciência**.

---

# 7. O que deve ser completamente redesenhado

| Alvo | Decisão | Justificativa concreta |
|---|---|---|
| **Navegação global e cabeçalhos** | **Redesenhar** | 6 níveis de cabeçalho; `Ferramentas` duplicado; barra lateral oculta mas viva; nomes divergentes (D1). |
| **Editor de circuitos (casca)** | **Reconstruir o layout; manter `CircuitDocument`, undo e canvas base** | Área útil mínima; ações dispersas; `__init__` com 562 linhas; sem arrastar da paleta. |
| **Design system** | **Consolidar** em um pacote `gui/design/` | 5 mecanismos de estilo; tokens herdados; paleta oficial ausente. |
| **Dashboard de Projetos** | **Reescrever** | Cartões aninhados; “primeiro experimento” sempre visível; informações ausentes. |
| **Bloch (layout)** | **Reorganizar**; manter o canvas 3D | A cena é pequena e os controles dispersos; o motor 3D funciona. |
| **Comparar** | **Reorganizar** | Resumo de diferenças e estado vazio. |
| **Estudos** | **Reorganizar** em fluxo de 3 passos | Hierarquia confusa. |
| **Tabela/histórico, resultados, mitigação** | **Ajustar** (sem reestruturar) | Problemas locais de formatação e estado vazio. |
| **Motor científico, workers, repositório** | **Não mexer** | Funcionam e carregam a rastreabilidade. |

---

# 8. Proposta da nova interface

## 8.1 Princípios

1. **Um contexto, três camadas:** barra do app → cabeçalho do contexto → abas do contexto.
2. **A tela segue a tarefa:** editor = área de desenho; Bloch = cena; estudos = fluxo; histórico = tabela.
3. **Camadas de informação:** número → leitura → origem/reprodução (todas acessíveis, nenhuma removida).
4. **Menos molduras, mais espaço e alinhamento.** Painéis só onde há agrupamento real.
5. **Ciência visível:** referência, incerteza, semente e limites aparecem junto do número.

## 8.2 Nova arquitetura de informação

Navegação **lateral compacta** (ícones + rótulo, recolhível), reaproveitando `Sidebar` (já existe, 274 linhas) — decisão a validar:

```
Projetos
Laboratório        (Preparar · Circuito · Observar)
Investigação       (Estudos · Mitigação ZNE · Comparar)
Registros          (Histórico · Caderno · Relatórios)
Aprender           (Exemplos · Conceitos)
—
Buscar (Ctrl+K)    Preferências
```

Justificativa: o Entrela tem **seis áreas de trabalho de igual importância**; um menu superior de 3 itens + “Ferramentas” escondia 9 destinos. A lateral mostra tudo, mantém o contexto e libera a altura (hoje consumida por 3 faixas de cabeçalho). **Alternativa (S):** manter barra superior mas com as 5 áreas e abas contextuais, se a largura vertical for mais importante em telas 1366×768.

**Cabeçalho do contexto (uma linha, 48 px):** `Projeto › Execução` · **chip de estado** · ação primária contextual · menu “Mais…”.

## 8.3 Identidade visual

Direção: **“laboratório noturno”** — escuro profundo, ciano como cor de *informação/ação* e **âmbar como cor de atenção/derivada** (ruído, ZNE, avisos), em vez de ciano para tudo.

| Token | Valor inicial | Papel |
|---|---|---|
| `bg` | `#080C12` | fundo do app |
| `surface-1` | `#0D141E` | áreas de trabalho |
| `surface-2` | `#111B28` | painéis, campos |
| `line-subtle` | `#1B2A3B` | divisores (decorativos) |
| `line-control` | `#4C6378` (≥ 3:1) | bordas de controles |
| `text` | `#F4F2ED` | texto principal |
| `text-muted` | `#9CA8B5` | auxiliar (7,2:1) |
| `accent` | `#7EC8E3` | ação primária, foco, seleção |
| `accent-blue` | `#4A82C7` | **somente** elementos gráficos e texto ≥ 18 px (4,4:1) |
| `warm` | `#D59A54` | ruído, ZNE, atenção |
| Semânticos | sucesso/erro/aviso/info derivados, ≥ 4,5:1 | estados |

Valores são **ponto de partida**; devem ser validados com os tokens reais e as capturas. Manter os temas **Claro** e **Grafite**, derivados dos mesmos tokens (hoje divergem em estrutura).

- Tipografia: IBM Plex Sans + **IBM Plex Mono embarcada** (licença OFL, já usada) para números e identificadores; escala `12/13/14/16/20/28`; títulos de página reduzidos (20 px) porque o contexto fica no cabeçalho.
- Raio único (6 px), um nível de elevação, sem sombras decorativas.
- Gráficos: paleta qualitativa de 6 cores auditada para daltonismo + legenda/rótulos diretos.

## 8.4 Telas-chave

1. **Projetos.** Retomada em destaque (último trabalho + estado), tabela/lista de projetos com data, nº de execuções e última métrica; “Primeiro experimento” só em estado vazio.
2. **Preparar (Hamiltoniano).** Três colunas: seções (âncoras) | formulário em rolagem única com “Avançado” recolhido | **resumo executável** fixo (protocolo, custo, validação). Modo guiado vira *dicas contextuais*, não etapas obrigatórias.
3. **Editor de circuitos.** Canvas em tela cheia da área; **paleta recolhível** à esquerda (busca + categorias + arrastar-e-soltar); **inspetor** à direita só quando há seleção; **barra única** de ações agrupadas (Arquivo · Editar · Visualizar · Executar); resultado em **painel inferior recolhível**. Seleção por retângulo, mini-mapa para circuitos longos (S).
4. **Observar.** Faixa de métricas (valor ± incerteza, referência, leitura em uma frase) → vistas por abas → ações com hierarquia (Exportar, Comparar, Reexecutar). Contagens com probabilidade e barra de erro.
5. **Bloch.** Cena ocupa a área; lista de qubits à esquerda com valores x, y, z, pureza; controles agrupados à direita; transporte (play/passo) como barra fina inferior.
6. **Comparar.** Seletores largos; faixa “O que mudou” (Δ de parâmetros) antes dos gráficos; carregamento automático.
7. **Estudos.** Stepper “Pergunta → Parâmetros → Resultado”; resultados com contexto (execução, semente, parâmetros) no cabeçalho do gráfico.
8. **Histórico.** Tabela densa com formatação padrão; detalhe lateral; ações com rótulo.

## 8.5 Referências (para inspirar princípios, não copiar)

- **VS Code / JetBrains:** barra de atividades + painéis redimensionáveis + paleta de comandos → modelo de navegação por área e `Ctrl+K`.
- **Quirk (Craig Gidney) e IBM Quantum Composer:** edição de circuito centrada no canvas, arrastar da paleta, inspeção de estado ao lado → R-01.
- **Observable / JupyterLab:** número + contexto + proveniência próximos → faixa de métricas.
- **Figma (propriedades à direita):** inspetor contextual → editor.
- **Material/Carbon (dados):** tabelas densas e estados vazios → `ScientificTable`, `EmptyState`.

---

# 9. Plano de implementação

Princípios de execução: **ciência e dados congelados**; testes existentes devem continuar verdes; cada etapa entrega algo utilizável e revisável; capturas antes/depois por etapa com `scripts/preview_interface.py`.

| Etapa | Entregas | Arquivos prováveis | Dependências | Riscos | Critérios de validação | Compl. |
|---|---|---|---|---|---|---|
| **0. Rede de segurança** | Harness de medição (abertura, troca de página, memória); captura de linha de base em 3 tamanhos × 3 temas; testes de geometria básicos; remover código morto | `scripts/`, `tests/`, `gui/styles.py` (remover), `collapsible_box.py`, `metric_card.py`, `status.py`, `animation_worker.py` | — | Remoção quebrar import dinâmico (mitigar: suíte + `grep`) | Suíte verde; linha de base registrada | Baixa |
| **1. Fundação visual** | Pacote `gui/design/` com tokens, `ThemeManager`, componentes base (`PageHeader`, `ActionBar`, `Section`, `FormRow`, `MetricStrip`, `EmptyState`, `StatusBanner`, `ConfirmDialog`, `TabStrip`); nova paleta; QPlexMono; formatação científica | `gui/theme.py`, `gui/design_system.py`, `gui/palettes.py`, `gui/controllers/appearance.py`, `gui/formatting.py`, `gui/widgets/button.py`, `card.py`, `data_table.py` | Etapa 0 | Regressões visuais em 16 destinos × 3 temas; `scale_fonts` por regex | Contraste ≥ AA nos tokens; capturas aprovadas; testes `test_visual_profiles`, `test_appearance_preferences` verdes | Alta |
| **2. Estrutura e navegação** | `NavigationRegistry`, nova navegação (lateral ou superior), cabeçalho de 3 camadas, `JobCoordinator`, `SessionState`; extração de controllers de `MainWindow` | `gui/main_window.py`, `gui/navigation.py`, `controllers/navigation.py`, `widgets/topbar.py`, `widgets/sidebar.py`, `pages/experiment_workspace.py`, `section_workspace.py` | Etapa 1 | **Maior risco:** `MainWindow` é acoplada e coberta por muitos testes de navegação; trocar rotas pode quebrar `test_navigation_*`, `test_direct_navigation`, `test_task_workspaces` | Todos os destinos continuam alcançáveis; ≤ 3 camadas; `MainWindow` < 800 linhas; testes de navegação adaptados | Alta |
| **3. Projetos, Preparar e Editor** | Dashboard novo; formulário Preparar com resumo executável; editor reorganizado (paleta recolhível, drag & drop, barra única, inspetor contextual) | `pages/dashboard.py`, `controllers/projects.py`, `pages/simulation.py`, `panels/config_panel.py`, `widgets/circuit_editor.py`, `circuit_canvas.py`, `circuit_inspector.py`, `circuit_page` | Etapa 2 | Editor: regressão em undo/redo, copiar/colar, rascunho (`restore_draft`, `draft_state`) | `test_circuit_editor`, `test_circuit_accessibility`, `test_project_workbench`, `test_simulation_workbench` verdes; ≥ 60 % da altura do editor para o canvas em 1440×900 | Alta |
| **4. Visualização científica** | Bloch reorganizado; faixa de métricas com incerteza; contagens com probabilidade e erro; estados vazios | `pages/bloch.py`, `widgets/bloch_canvas.py`, `bloch_controls.py`, `state_inspector.py`, `pages/results.py`, `tabs/results_tab.py`, `core/figures.py` (**apenas estilo**) | Etapa 1 | Tocar `core/figures.py` pode alterar figuras exportadas: **proibido alterar dados**; só estilo, com testes `test_figure_consistency`, `test_graph_integrity` | Mesmos números antes/depois (teste de regressão numérica); figuras exportadas idênticas em dados | Média |
| **5. Estudos, comparação e relatórios** | Stepper de estudos; “O que mudou” em Comparar; exportação unificada; histórico | `pages/analysis.py`, `comparison.py`, `history.py`, `mitigation.py`, `documentation.py`, `notebook.py`, `core/export.py`, `core/report.py` (**só apresentação**) | Etapas 1–2 | Exportações são compromissos de reprodutibilidade; relatórios PDF | `test_documentation_*`, `test_scientific_exports`, `test_study_import` verdes; pacotes ZIP idênticos | Média |
| **6. Refinamento** | Atalhos, acessibilidade, movimento funcional, responsividade (1024×768 até 4K), desempenho medido, documentação e manual atualizados | `main_window.py` (comandos), `core/documentation.py`, `gui/manual.py`, docs | Todas | Escopo infinito: fechar por critérios | A-01…A-08 atendidos; metas de desempenho definidas na Etapa 0 | Média |

**Ordem recomendada:** 0 → 1 → 2 → (3 ∥ 4) → 5 → 6. Etapas 3 e 4 podem andar em paralelo por serem independentes após a 2.

**Estimativa:** não estimo prazos em dias; a Etapa 2 é a de maior incerteza (acoplamento de `MainWindow`).

---

# 10. Decisões que preciso de você antes de começar

1. **Navegação:** barra **lateral** (recomendado: seis áreas, mais altura útil) ou **superior** com 5 áreas + abas contextuais?
2. **Paleta:** adoto os tokens da seção 8.3 (derivados da sua referência `#080C12`…, com âmbar como cor de atenção) e migro os três temas para eles?
3. **Escopo da primeira entrega:** Etapas 0–2 (fundação + navegação) como primeira PR, ou incluir o editor (Etapa 3) já?
4. **Rótulo “Referência no TCC”:** renomear para “Referência” (sem alterar os dados salvos)?
5. **Modo guiado:** converter em dicas contextuais (U-01) ou manter como assistente em etapas?

---

# 11. Resumo executivo

- O Entrela tem **base científica e de dados sólida** e uma **interface funcional com cuidados de acessibilidade**, mas a **navegação em camadas, o design system fragmentado e telas com espaço mal distribuído** limitam o produto.
- Os problemas mais importantes e **comprovados**: 6 níveis de cabeçalho; `Ferramentas` escondendo 9 destinos; editor com área de desenho mínima e sem arrastar-e-soltar; bordas de baixo contraste; textos cortados; `MainWindow` com 2 186 linhas; 5 arquivos mortos; paleta de referência ausente no código; 1 trabalho por vez.
- **Nenhuma funcionalidade deve ser removida.** A reformulação é de **estrutura, hierarquia e componentes**; o motor, os workers e os modelos científicos permanecem.

---

# 12. Execução dos testes existentes

`pytest -q` (Qt offscreen, Linux, Python 3.12): **700 passed em 1308 s (21 min 48 s)**, sem falhas. A suíte é verde na linha de base, mas lenta; isso pesa na Etapa 0 (separar testes rápidos de testes de interface pesados).
