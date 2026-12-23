<p align="center"><img src="imagens/capa.gif" alt="Atalaia: estrelas não são sinal de segurança" width="960"></p>

**Português** | [English](#english)

# Atalaia

**Avisa antes do perigo entrar.**

O Atalaia examina servidores MCP, skills e agentes de IA **antes** de você instalar. A análise é feita no seu computador, sem executar o que foi baixado.

> ⭐ **Estrelas não são sinal de segurança.** Um projeto popular também pode ser perigoso.
>
> Nenhuma análise garante 100% de segurança.

Do Brasil para o mundo, em português e inglês.

## Baixar

Acesse [Releases](https://github.com/gazzire/Atalaia/releases) e baixe a versão do seu sistema:

- **Windows:** baixe `Atalaia-Windows.zip`, descompacte e abra `Atalaia.exe`. Se o Windows exibir um aviso, clique em "Mais informações" e depois em "Executar assim mesmo".
- **Mac (Apple Silicon):** baixe `Atalaia-Mac.zip`, descompacte e tente abrir. Depois, libere em Ajustes, Privacidade e Segurança.

## O que já faz

- Exame por link do GitHub, pasta, arquivo ou pacote fechado
- "Promete" contra "pode fazer", com o que fazer em cada caso
- Ordem escondida, texto invisível, chaves, CPF e cartão
- Alertas na tela, no computador, webhook, Telegram e e-mail
- Vigia o que é instalado ou alterado (com o app aberto)
- Isolar e desfazer
- Conexões em tempo real (quem fala com quem)
- Histórico local de 30 dias, comparação entre exames, alarme falso
- Lista da comunidade pelo próprio GitHub
- Resumo em três linhas e botão com a ação recomendada
- Senhas dos alertas no cofre do sistema
- Opção de iniciar com o computador

## Quanto ele acerta

Medido nos 32 exemplos rotulados do projeto [skill-scanner](https://github.com/cisco-ai-defense/skill-scanner):
dos 17 perigosos, 13 ficaram vermelhos, 2 amarelos e 2 passaram como verdes. Nenhum dos 12 seguros ficou vermelho.
As regras foram ajustadas olhando esses exemplos, então **o número é otimista**.

## O que ainda não faz

- Bloquear conexões
- Acompanhar o que um MCP faz durante o uso
- Consultar falhas conhecidas (CVE) em pacotes
- Julgamento por IA
- Usar os motores da NVIDIA ou da Cisco
- Versão para celular

## Limites

O exame é por regras. Código escrito para escapar consegue passar, e projetos legítimos podem sair vermelhos.
Vermelho significa "confira antes". Verde não é garantia.

## Para quem programa

    pip install -r requirements.txt
    python3 atalaia.py                 # janela
    python3 atalaia.py <alvo>          # terminal: 0 verde, 1 amarelo, 2 vermelho, 3 falhou
    python3 atalaia.py --mcp           # servidor MCP (stdio)
    python3 -m unittest discover -s tests

## Comunidade

Use o botão **Compartilhar**. Cada envio é revisado antes de entrar em `comunidade.json`.
É opinião sobre uma versão exata, nunca garantia.

Licença Apache-2.0.

---

# English

**Warns you before danger gets in.**

Atalaia scans MCP servers, AI skills and agents **before** you install them. Scans run on your computer, without executing what was downloaded.

> ⭐ **Stars are not a sign of safety.** A popular project can still be dangerous.
>
> No scan guarantees 100% safety.

Made in Brazil for the world. Choose English on the first screen.

## Download

Go to [Releases](https://github.com/gazzire/Atalaia/releases) and download the version for your system:

- **Windows:** download `Atalaia-Windows.zip`, unzip it and open `Atalaia.exe`. If Windows shows a warning, click "More info", then "Run anyway".
- **Mac (Apple Silicon):** download `Atalaia-Mac.zip`, unzip it and try to open it. Then allow it in System Settings, Privacy & Security.

## What it already does

- Scans a GitHub link, folder, file or packaged archive
- Compares what it "promises" with what it "can do", and tells you what to do in each case
- Finds hidden instructions, invisible text, keys, CPF numbers (Brazilian taxpayer ID) and card numbers
- Sends alerts on screen, on the desktop, and by webhook, Telegram and email
- Watches what gets installed or changed (while the app is open)
- Quarantine and undo
- Live connections (who is talking to whom)
- 30-day local history, scan comparison and false alarm marking
- Community list hosted on GitHub itself
- Three-line summary and a button with the recommended action
- Alert passwords kept in the system vault
- Option to start with the computer

## How accurate it is

Measured on the 32 labeled examples from the [skill-scanner](https://github.com/cisco-ai-defense/skill-scanner) project:
of the 17 dangerous ones, 13 came out red, 2 yellow and 2 passed as green. None of the 12 safe ones came out red.
The rules were tuned while looking at these examples, so **the number is optimistic**.

## What it does not do yet

- Block connections
- Follow what an MCP server does while in use
- Look up known vulnerabilities (CVEs) in packages
- AI-based judgment
- Use the NVIDIA or Cisco engines
- Mobile version

## Limits

The scan is rule-based. Code written to evade it can get through, and legitimate projects can come out red.
Red means "check first". Green is not a guarantee.

## For developers

    pip install -r requirements.txt
    python3 atalaia.py                 # window
    python3 atalaia.py <target>        # terminal: 0 green, 1 yellow, 2 red, 3 failed
    python3 atalaia.py --mcp           # MCP server (stdio)
    python3 -m unittest discover -s tests

## Community

Use the **Share** button. Every submission is reviewed before it goes into `comunidade.json`.
It is an opinion about one exact version, never a guarantee.

Apache-2.0 license.
