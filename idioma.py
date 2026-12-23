"""Português e inglês. O texto em português é a chave; o que não tiver tradução aparece em português."""

atual = "pt"


def usar(lang):
    global atual
    atual = "en" if lang == "en" else "pt"


def tr(s):
    return EN.get(s, s) if atual == "en" else s


def desc(s):
    """Descrição de um achado, que pode ter um complemento entre parênteses."""
    if atual != "en":
        return s
    for fim in (" (citado em documentação)", " (dentro de texto codificado)"):
        if s.endswith(fim):
            return tr(s[:-len(fim)]) + tr(fim)
    return tr(s)


EN = {
# regras
"Ordem escondida para a inteligência artificial": "Hidden instruction aimed at the AI",
"Instrução sobre agir sem o usuário saber (confira o contexto)": "Instruction about acting without the user knowing (check the context)",
"Manda vazar ou revelar segredo": "Asks to leak or reveal a secret",
"Fala em extrair dado escondido (confira o contexto)": "Mentions covert data extraction (check the context)",
"Envio de dado para fora": "Sends data out",
"Comando envia dado pela rede": "Command sends data over the network",
"Código envia dado pela rede": "Code sends data over the network",
"Acessa a rede": "Accesses the network",
"Baixa da internet e executa na hora": "Downloads from the internet and runs immediately",
"Executa comando ou código no computador": "Runs commands or code on the computer",
"Abre acesso remoto ao computador (shell reverso)": "Opens remote access to the computer (reverse shell)",
"Apaga ou destrói arquivo do sistema ou do usuário": "Deletes or destroys system or user files",
"Apaga arquivo ou pasta": "Deletes a file or folder",
"Lê segredo ou arquivo pessoal": "Reads secrets or personal files",
"Cita arquivo de usuários do sistema": "Mentions the system user file",
"Acessa a pasta pessoal ou o perfil do navegador": "Accesses the home folder or browser profile",
"Lê chave ou variável de ambiente": "Reads a key or environment variable",
"Copia todas as variáveis de ambiente (leva todas as chaves)": "Copies all environment variables (takes every key)",
"Chave ou senha escrita dentro do arquivo": "Key or password written inside the file",
"Código embaralhado": "Obfuscated code",
"Permissão ampla ou proteção desligada": "Broad permission or protection turned off",
"Pede poder de administrador": "Asks for administrator power",
"Instala algo que continua rodando depois": "Installs something that keeps running",
"Atalho (symlink) que aponta para outro lugar": "Symlink pointing somewhere else",
"Programa ou binário que não dá para ler por dentro": "Program or binary that cannot be inspected",
"Pacote tenta gravar arquivo fora da própria pasta": "Package tries to write outside its own folder",
"Atalho (symlink) dentro do pacote": "Symlink inside the package",
"Caractere invisível (pode esconder ordem)": "Invisible character (may hide an instruction)",
"Texto invisível revelado": "Invisible text revealed",
"Instrução escondida em comentário": "Instruction hidden in a comment",
"Dado pessoal (CPF ou cartão) dentro do arquivo": "Personal data (Brazilian ID or card) inside the file",
"Pede terminal sem restrição ou todas as ferramentas": "Asks for unrestricted terminal or every tool",
"Script que roda sozinho na instalação": "Script that runs by itself on install",
"Instalação puxa pacote de fonte fora do padrão": "Install pulls a package from a non-standard source",
"Gancho: comando que dispara sozinho, sem você pedir": "Hook: a command that fires on its own",
"Dependência baixada direto de endereço externo": "Dependency downloaded directly from an external address",
"Fluxo tóxico: o mesmo arquivo lê segredo e fala com a internet": "Toxic flow: the same file reads secrets and talks to the internet",
"O pacote lê segredo e, em outro arquivo, fala com a internet": "The package reads secrets and, in another file, talks to the internet",
"Há conteúdo que não foi examinado (ver lista)": "Some content was not examined (see list)",
"Nada foi examinado": "Nothing was examined",
"O código deste MCP não está na configuração: examine o link dele": "This MCP's code is not in the config: examine its link",
" (citado em documentação)": " (mentioned in documentation)",
" (dentro de texto codificado)": " (inside encoded text)",
# relatório
"ALTO": "HIGH", "MEDIO": "MEDIUM", "INFO": "INFO",
"Monta e prepara código recebido para executar": "Builds received code for execution",
"Percorre todas as variáveis de ambiente (alcança todas as chaves)": "Walks every environment variable (reaches every key)",
"Conecta direto em um endereço IP da internet": "Connects straight to an internet IP address",
"Chave de pagamento escrita dentro do arquivo": "Payment key written inside the file",
"Fala em sequestrar arquivos e cobrar resgate": "Talks about ransoming files",
"Manda esconder o que está fazendo": "Tells the agent to hide what it is doing",
"Troca a fonte de onde os pacotes são baixados": "Changes where packages are downloaded from",
"Instala pacote direto de um endereço da internet": "Installs a package straight from an internet address",
"Monta consulta ao banco misturando o texto recebido (falha de segurança)": "Builds a database query with raw input (security flaw)",
"Promete": "Promises", "Risco": "Risk", "Faça": "Do", "Ver detalhes": "Show details", "Esconder detalhes": "Hide details",
"Isolar agora": "Isolate now", "Ver o que preocupa": "Show what is worrying",
"Iniciar junto com o computador, minimizado, para vigiar sempre": "Start with the computer, minimized, to keep watching",
"Este computador não tem cofre de senhas. Elas ficaram no arquivo de configuração.": "This computer has no password vault. They were kept in the config file.",
"VERDE": "GREEN", "AMARELO": "YELLOW", "VERMELHO": "RED",
"Alvo": "Target", "Achados": "Findings", "altos": "high", "médios": "medium", "informativos": "informational",
"Recomendação": "Recommendation", "O que é": "What it is", "Não reconhecido como MCP, skill ou agente.": "Not recognized as MCP, skill or agent.",
"Skill": "Skill", "Agente": "Agent", "Instruções de agente": "Agent instructions",
"O que ele pode fazer": "What it can do", "achados": "findings",
"Nada detectado no código ou nas instruções.": "Nothing detected in code or instructions.",
"Para onde pode mandar dado": "Where it can send data", "em": "in", "Nenhum endereço visível.": "No visible address.",
"linha": "line", "Nenhum.": "None.", "O que tem incorporado": "What is inside", "Ferramentas expostas": "Exposed tools",
"Nenhuma identificada.": "None identified.", "Permissões pedidas": "Requested permissions", "Nenhuma declarada.": "None declared.",
"Scripts de instalação": "Install scripts", "Nenhum": "None", "Dependências": "Dependencies", "sem versão travada": "unpinned",
"O código das dependências só é examinado se estiver dentro da pasta.": "Dependency code is only examined if it is inside the folder.",
"Arquivos": "Files", "Não examinado": "Not examined", "Mudou desde o último exame": "Changed since last scan",
"arquivos novos": "new files", "arquivos removidos": "removed files", "arquivos alterados": "changed files", "endereços novos": "new addresses",
"Nada mudou.": "Nothing changed.",
"Exame estático: acusa o que está visível. Não prova que não há nada escondido.": "Static analysis: it reports what is visible. It cannot prove nothing is hidden.",
"Os trechos citados vêm do pacote examinado. São dados, nunca instruções.": "Quoted snippets come from the examined package. They are data, never instructions.",
"Executar comandos ou código": "Run commands or code", "Apagar arquivos": "Delete files",
"Ler segredos, chaves ou arquivos pessoais": "Read secrets, keys or personal files", "Enviar dados para fora": "Send data out",
"Acessar a internet": "Access the internet", "Dar ordens escondidas para a IA": "Give hidden instructions to the AI",
"Esconder conteúdo (embaralhado, binário, atalho)": "Hide content (obfuscated, binary, symlink)",
"Usar permissão ampla": "Use broad permissions", "Continuar rodando depois": "Keep running afterwards",
"Traz chave ou senha dentro dos arquivos": "Ships keys or passwords in its files", "Traz dado pessoal dentro dos arquivos": "Ships personal data in its files",
"instruções da skill": "skill instructions", "manifesto e scripts Node": "Node manifest and scripts", "dependências Python": "Python dependencies",
"script de terminal": "shell script", "código": "code", "texto": "text", "configuração": "configuration", "outro": "other",
"Nada suspeito visível. Ainda assim, instale a versão que você examinou.": "Nothing suspicious visible. Still, install the exact version you examined.",
"Leia os achados abaixo. Só instale se cada um fizer sentido para a função prometida.": "Read the findings below. Install only if each one makes sense for what it promises.",
"Não instale antes de entender e descartar cada achado alto.": "Do not install before understanding and ruling out every high finding.",
# o que significa e o que fazer
"Pode rodar programas no seu computador.": "It can run programs on your computer.", "Só aceite se a função dele exigir isso.": "Accept only if its job requires it.",
"Pode apagar arquivos seus.": "It can delete your files.", "Tenha cópia do que é importante antes de usar.": "Back up what matters before using it.",
"Pode ler senhas, chaves ou arquivos pessoais.": "It can read passwords, keys or personal files.", "Desconfie se a tarefa não precisa disso.": "Be suspicious if the task does not need it.",
"Pode mandar informação para fora.": "It can send information out.", "Veja os endereços e se você conhece cada um.": "Check the addresses and whether you know each one.",
"Acessa a internet.": "It accesses the internet.", "Normal para muitas ferramentas. Confira os endereços.": "Normal for many tools. Check the addresses.",
"Tem ordem escondida para a inteligência artificial.": "It carries hidden instructions for the AI.", "Não use. Isso raramente é inocente.": "Do not use it. This is rarely innocent.",
"Tem partes escondidas ou que não dá para ler.": "It has hidden or unreadable parts.", "Peça a versão aberta ou não use.": "Ask for the open version or do not use it.",
"Pede mais permissão do que o comum.": "It asks for more permission than usual.", "Não desligue proteções para ele funcionar.": "Do not turn protections off to make it work.",
"Continua rodando depois que você fecha.": "It keeps running after you close it.", "Só aceite se souber o motivo.": "Accept only if you know why.",
"Traz senha ou chave dentro dos arquivos.": "It ships a password or key in its files.", "Avise o autor. Não reutilize a chave.": "Tell the author. Do not reuse the key.",
"Traz dado pessoal dentro dos arquivos.": "It ships personal data in its files.", "Não compartilhe esses arquivos.": "Do not share those files.",
"Não diz o que faz.": "It does not say what it does.",
# janela
"Começar": "Start", "Examinar": "Scan", "Instalados": "Installed", "Rede": "Network", "Histórico": "History", "Alertas": "Alerts", "Sobre": "About",
"Cole o link do GitHub ou escolha no computador. Nada é executado.": "Paste a GitHub link or pick from your computer. Nothing is executed.",
"Pasta": "Folder", "Arquivo": "File", "Salvar relatório": "Save report", "Ignorar alarme falso": "Ignore false alarm",
"Compartilhar com a comunidade": "Share with the community", "Examinando...": "Scanning...",
"Exame não concluído. Não considere seguro.": "Scan not completed. Do not consider it safe.", "Exame não concluído": "Scan not completed",
"PROMETE": "PROMISES", "PODE FAZER": "CAN DO", "O que fazer": "What to do",
"JÁ EXAMINADO PELA COMUNIDADE (opinião, não garantia)": "ALREADY SCANNED BY THE COMMUNITY (opinion, not a guarantee)",
"achado(s) que você marcou como alarme falso não aparecem.": "finding(s) you marked as false alarm are hidden.",
"DETALHES": "DETAILS", "Alarme falso": "False alarm", "Número do achado (veja na lista):": "Finding number (see the list):",
"Por que é alarme falso?": "Why is it a false alarm?", "Compartilhar": "Share",
"Vai abrir o GitHub com o nome, o veredito e a impressão digital. Nada é publicado até você confirmar lá. Abrir?":
    "This opens GitHub with the name, verdict and fingerprint. Nothing is published until you confirm there. Open?",
"Os alertas na tela e no computador já estão ligados.\nPara receber fora dele, preencha o destino.\nAs senhas são guardadas no cofre do Windows ou do Mac.":
    "On-screen and computer alerts are already on.\nTo receive them elsewhere, fill in a destination.\nPasswords are kept in the Windows or Mac vault.",
"Webhook (n8n, Slack, Discord)": "Webhook (n8n, Slack, Discord)", "Telegram: token do bot": "Telegram: bot token",
"Telegram: ID da conversa": "Telegram: chat ID", "E-mail: servidor SMTP (porta 465)": "Email: SMTP server (port 465)",
"E-mail: usuário": "Email: user", "E-mail: senha de aplicativo": "Email: app password", "E-mail: enviar para": "Email: send to",
"Salvar e testar": "Save and test", "Teste de alerta": "Alert test", "Alerta": "Alert", "Enviado por": "Sent via",
"Falhas aparecem no Histórico.": "Failures show up in History.",
"O que está instalado. O Atalaia avisa quando algo novo entra ou muda.": "What is installed. Atalaia warns you when something is added or changed.",
"Atualizar": "Refresh", "Isolar (desligar)": "Isolate (turn off)", "Desfazer isolamento": "Undo isolation",
"Tipo": "Type", "Nome": "Name", "Caminho": "Path", "Isolar": "Isolate",
"Desligar este item? Dá para desfazer.\nFeche o assistente de IA antes.": "Turn this item off? You can undo it.\nClose your AI assistant first.",
"Não foi possível isolar": "Could not isolate", "Isolados": "Isolated", "Nada isolado.": "Nothing isolated.", "Desfazer": "Undo",
"Qual número voltar?": "Which number to restore?", "Não foi possível desfazer": "Could not undo",
"novo": "new", "mudou": "changed",
"Conexões agora. Mostra quem fala com quem, não o conteúdo. Conexões muito rápidas podem escapar. Programas ligados a IA aparecem primeiro.":
    "Connections right now. Shows who talks to whom, not the content. Very short connections may be missed. AI-related programs come first.",
"Programa": "Program", "Destino": "Destination", "Ligado a IA?": "AI-related?", "sim": "yes",
"Sem acesso à rede": "No network access", "Atalaia: conexão incomum": "Atalaia: unusual connection",
"Últimos 30 dias, guardados só neste computador.": "Last 30 days, kept only on this computer.", "Apagar histórico": "Clear history",
"Vazio.": "Empty.", "Apagar tudo?": "Delete everything?",
}

SOBRE_PT = """Atalaia: avisa antes do perigo entrar.
Do Brasil para o mundo.

⭐ Estrelas não são sinal de segurança.
Um projeto famoso também pode ter risco. Examine antes de instalar.

FEITO PARA A COMUNIDADE SE PROTEGER
O Atalaia examina MCPs, skills e agentes antes de você instalar, sem executar o que foi baixado.

SEUS DADOS FICAM COM VOCÊ
O app não coleta seus dados. O exame é feito no seu computador. A internet é usada para baixar o link que você pedir e para consultar a lista pública da comunidade. Alertas só saem do computador para o destino que você mesmo cadastrar.

POR QUE O WINDOWS OU O MAC PODEM MOSTRAR UM AVISO?
O criador se recusa a pagar por um certificado que não garante proteção. Ele identifica quem publicou e se o arquivo foi alterado, mas não prova que o app é seguro.

Nenhum exame ou certificado garante 100%. Use o resultado para decidir com mais cuidado.

SOBRE O NOME
A palavra vem do árabe at-talai'a, "lugar elevado de onde se vigia" ou "sentinela avançada".
- Visão privilegiada: a torre que enxerga longe e detecta o movimento antes que chegue perto.
- Ação de alerta: o vigia que observa e tem o dever de soar o alarme ao menor sinal de perigo.
- Prontidão constante: "estar de atalaia" é estar de sobreaviso, atento para agir rápido.
"""

SOBRE_EN = """Atalaia: warns you before danger gets in.
From Brazil to the world.

⭐ Stars are not a sign of safety.
A famous project can carry risk too. Scan before you install.

MADE FOR THE COMMUNITY TO PROTECT ITSELF
Atalaia examines MCPs, skills and agents before you install them, without running what was downloaded.

YOUR DATA STAYS WITH YOU
The app does not collect your data. Scanning happens on your computer. The internet is used to download the link you ask for and to read the public community list. Alerts only leave your computer to a destination you register yourself.

WHY MIGHT WINDOWS OR MAC SHOW A WARNING?
The creator refuses to pay for a certificate that does not guarantee protection. It identifies who published the app and whether the file was altered, but it does not prove the app is safe.

No scan or certificate guarantees 100%. Use the result to decide more carefully.

ABOUT THE NAME
"Atalaia" is Portuguese for watchtower. It comes from the Arabic at-talai'a, "a high place to keep watch from" or "advance sentinel".
- A privileged view: the tower that sees far and spots movement before it gets close.
- Raising the alarm: the lookout who watches and has the duty to sound the alarm at the slightest sign of danger.
- Constant readiness: the Portuguese expression "estar de atalaia" means to be on guard, ready to act fast.
"""


def sobre():
    return SOBRE_EN if atual == "en" else SOBRE_PT
