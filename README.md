<p align="center"><img src="imagens/capa.gif" alt="Atalaia: estrelas não são sinal de segurança" width="960"></p>

<a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Ler%20em-Portugu%C3%AAs-009c3b?style=for-the-badge" alt="Ler em Português"></a>

# Atalaia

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
