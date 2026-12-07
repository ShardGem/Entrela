# Identidade visual da referência web

O aplicativo desktop mantém PySide6 e seus fluxos científicos; a interface React/TypeScript do ZIP foi usada como referência visual, não como substituta do aplicativo.

O perfil **Azul Editorial · referência web** aproxima o desktop da composição enviada: superfícies claras, navegação azul-noite, azul-violeta nas ações principais, contornos discretos e botões secundários claros. Ele é o padrão para instalações novas. Preferências já salvas continuam prevalecendo; para ativá-lo manualmente, abra **Preferências → Aparência → Tema**.

Os demais perfis, controles científicos, cálculos, dados e arquivos locais continuam disponíveis. O tema apenas modifica a apresentação e preserva as configurações e resultados registrados.

## Executar

No Windows, dentro da pasta do projeto:

```powershell
python -m pip install .
entrela
```

Para executar diretamente do checkout sem instalar o comando:

```powershell
python app.py
```

O pacote desktop continua usando Python, PySide6 e Qiskit/Aer. O site de referência não é necessário para executar o aplicativo.
