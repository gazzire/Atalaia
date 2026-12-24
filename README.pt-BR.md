<p align="center"><img src="imagens/capa.gif" alt="Atalaia: estrelas não são sinal de segurança" width="960"></p>

<a href="README.md"><img src="https://img.shields.io/badge/Read%20in-English-012169?style=for-the-badge" alt="Read in English"></a>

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
