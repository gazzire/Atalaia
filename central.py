"""O que o app faz além do exame: histórico, instalados, isolamento, alertas, rede, comunidade."""
import hashlib, json, os, shutil, smtplib, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request
from email.message import EmailMessage
from pathlib import Path

import idioma, motor, relatorio

REPO = "gazzire/Atalaia"
LISTA = f"https://raw.githubusercontent.com/{REPO}/main/comunidade.json"

PODE = {  # o que significa e o que fazer, em português simples
    "comando": ("Pode rodar programas no seu computador.", "Só aceite se a função dele exigir isso."),
    "apagar": ("Pode apagar arquivos seus.", "Tenha cópia do que é importante antes de usar."),
    "segredo": ("Pode ler senhas, chaves ou arquivos pessoais.", "Desconfie se a tarefa não precisa disso."),
    "envio": ("Pode mandar informação para fora.", "Veja os endereços e se você conhece cada um."),
    "rede": ("Acessa a internet.", "Normal para muitas ferramentas. Confira os endereços."),
    "ordem": ("Tem ordem escondida para a inteligência artificial.", "Não use. Isso raramente é inocente."),
    "oculto": ("Tem partes escondidas ou que não dá para ler.", "Peça a versão aberta ou não use."),
    "permissao": ("Pede mais permissão do que o comum.", "Não desligue proteções para ele funcionar."),
    "persistencia": ("Continua rodando depois que você fecha.", "Só aceite se souber o motivo."),
    "vazado": ("Traz senha ou chave dentro dos arquivos.", "Avise o autor. Não reutilize a chave."),
    "pessoal": ("Traz dado pessoal dentro dos arquivos.", "Não compartilhe esses arquivos."),
}


TRAVA = threading.RLock()     # vigilância, rede e alertas gravam ao mesmo tempo
SEGREDOS = ("webhook", "telegram_token", "smtp_senha")


def cofre():
    """Cofre de senhas do Windows ou do Mac. None se não houver."""
    try:
        import keyring
        from keyring.backends import fail
        k = keyring.get_keyring()
        return None if isinstance(k, fail.Keyring) or getattr(k, "priority", 0) <= 0 else k
    except Exception:
        return None


def config():
    c, k = ler("config.json", {}), cofre()
    if k:
        for nome in SEGREDOS:
            try:
                c[nome] = k.get_password("Atalaia", nome) or c.get(nome, "")
            except Exception:
                pass
    return c


def salvar_config(novos):
    """Senhas vão para o cofre. Sem cofre, ficam no arquivo e a tela avisa."""
    with TRAVA:
        c, k, no_cofre = dict(ler("config.json", {}), **novos), cofre(), True
        for nome in SEGREDOS:
            if nome not in c:
                continue
            try:
                if not k:
                    raise OSError("sem cofre")
                if c[nome]:
                    k.set_password("Atalaia", nome, c[nome])
                elif k.get_password("Atalaia", nome):
                    k.delete_password("Atalaia", nome)
                del c[nome]
            except Exception:
                no_cofre = False
        gravar("config.json", c)
        return no_cofre


def comando_inicio():
    if getattr(sys, "frozen", False):
        return [sys.executable, "--minimizado"]
    exe = Path(sys.executable)
    w = exe.with_name("pythonw.exe")
    return [str(w if w.exists() else exe), str(Path(__file__).with_name("atalaia.py")), "--minimizado"]


def agente_mac(home=None):
    return Path(home or Path.home()) / "Library" / "LaunchAgents" / "br.atalaia.plist"


def inicio_automatico(ligar=None):
    """Sem argumento, informa se está ligado. Vem desligado: quem liga é a pessoa."""
    if sys.platform == "win32":
        import winreg
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0,
                                winreg.KEY_READ | winreg.KEY_SET_VALUE) as r:
            if ligar is True:
                winreg.SetValueEx(r, "Atalaia", 0, winreg.REG_SZ, subprocess.list2cmdline(comando_inicio()))
            elif ligar is False:
                try:
                    winreg.DeleteValue(r, "Atalaia")
                except FileNotFoundError:
                    pass
            try:
                winreg.QueryValueEx(r, "Atalaia")
                return True
            except FileNotFoundError:
                return False
    if sys.platform == "darwin":
        p = agente_mac()
        if ligar is True:
            import plistlib
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(plistlib.dumps({"Label": "br.atalaia", "ProgramArguments": comando_inicio(), "RunAtLoad": True}))
        elif ligar is False:
            p.unlink(missing_ok=True)
        return p.exists()
    return None                     # outro sistema: não oferecido


def resumo(r):
    """Três linhas e a ação recomendada."""
    curto = [idioma.tr(PODE[c][0]) for c in ("ordem", "segredo", "envio", "apagar", "vazado", "persistencia", "comando") if c in r["pode"]]
    risco = " ".join(curto[:2]) or idioma.tr("Nada detectado no código ou nas instruções.")
    faca = idioma.tr(relatorio.ADVICE[r["veredito"]])
    return [f"{idioma.tr('Promete')}: {idioma.tr(r['promete'])[:160]}", f"{idioma.tr('Risco')}: {risco}",
            f"{idioma.tr('Faça')}: {faca}"]


def item_instalado(alvo, home=None):
    """O item instalado que corresponde ao que foi examinado, se houver."""
    try:
        a = Path(alvo).resolve()
    except OSError:
        return None
    return next((i for i in instalados(home) if i["tipo"] != "mcp" and Path(i["caminho"]).resolve() == a), None)


def base():
    d = Path(os.environ.get("ATALAIA_DIR") or Path.home() / ".atalaia")
    d.mkdir(parents=True, exist_ok=True)
    return d


def ler(nome, padrao):
    try:
        return json.loads((base() / nome).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao


def gravar(nome, dado):
    with TRAVA:
        p = base() / nome
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(dado, ensure_ascii=False, indent=1), encoding="utf-8")
        os.chmod(tmp, 0o600)
        os.replace(tmp, p)


def registrar(tipo, texto, **extra):
    """Histórico local, guardado por 30 dias."""
    with TRAVA:
        h = [e for e in ler("historico.json", []) if time.time() - e["quando"] < 30 * 86400]
        h.append(dict(quando=time.time(), tipo=tipo, texto=motor.clean(texto, 300), **extra))
        gravar("historico.json", h[-3000:])


def apagar_historico():
    gravar("historico.json", [])


def digital(scan):
    """Impressão digital dos arquivos: a mesma versão dá o mesmo valor."""
    return hashlib.sha256("".join(sorted(scan.files.values())).encode()).hexdigest()


def chave(achado):
    return hashlib.sha256(json.dumps([achado["id"], achado["path"].split("!")[-1], achado["text"]]).encode()).hexdigest()[:16]


def ignorar(alvo, achado, motivo):
    d = ler("ignorados.json", {})
    d.setdefault(alvo, {})[chave(achado)] = motivo
    gravar("ignorados.json", d)
    registrar("ignorado", f"{alvo}: {achado['desc']} ({motivo})")


def promete(alvo, scan):
    """A descrição que o próprio item dá de si."""
    p = Path(alvo)
    textos = {}
    for nome in ("SKILL.md", "package.json", "README.md"):
        try:
            if alvo.startswith("https://"):
                continue
            f = p / nome if p.is_dir() else p
            if f.name == nome and f.stat().st_size < 500_000:
                textos[nome] = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
    textos.update(getattr(scan, "textos", {}))
    for nome in ("SKILL.md", "package.json", "README.md"):
        t = textos.get(nome)
        if not t:
            continue
        if nome == "package.json":
            try:
                t = json.loads(t).get("description") or ""
            except (ValueError, AttributeError):
                t = ""
        elif nome == "SKILL.md":
            m = motor.re.search(r"(?m)^description[ \t]*:[ \t]*[>|]?[+-]?[ \t]*(.*(?:\n[ \t]+.*)*)", t)
            t = " ".join(m[1].split()).strip("\"'") if m else ""
        else:
            t = next((l for l in t.splitlines() if len(l.strip()) > 30 and l.strip()[0].isalpha()), "")
        if t.strip():
            return motor.clean(t, 300)
    return "Não diz o que faz."


def examinar(alvo, comparar=True):
    """Exame completo: motor, falsos alarmes ignorados, mudanças, comunidade e histórico."""
    scan, achados, veredito = motor.examine(alvo)
    ignorados = ler("ignorados.json", {}).get(alvo, {})
    vivos = [a for a in achados if chave(a) not in ignorados]
    sevs = {a["sev"] for a in vivos}
    veredito = "VERMELHO" if "alto" in sevs else "AMARELO" if "medio" in sevs else "VERDE"
    exames = ler("exames.json", {})
    anterior = exames.get(alvo)
    mudou = relatorio.diff(scan, anterior) if comparar and anterior else None
    dados = relatorio.data(scan, alvo, vivos, veredito)
    exames[alvo] = {"arquivos": dados["arquivos"], "enderecos": dados["enderecos"], "veredito": veredito}
    gravar("exames.json", exames)
    registrar("exame", f"{veredito}: {alvo}")
    caps = [c for c in PODE if any(a["cap"] == c and "documentação" not in a["desc"] for a in vivos)]
    return dict(alvo=alvo, scan=scan, achados=vivos, veredito=veredito, mudou=mudou, ignorados=len(achados) - len(vivos),
                promete=promete(alvo, scan), pode=caps, digital=digital(scan),
                relatorio=relatorio.markdown(scan, alvo, vivos, veredito, mudou))


# ---------- comunidade ----------
def comunidade(digital_, baixar=None):
    """Baixa a lista pública e compara aqui. Não informa a ninguém o que você examinou."""
    baixar = baixar or (lambda: urllib.request.urlopen(LISTA, timeout=10).read(2_000_000))
    try:
        return [motor.clean(str(e.get("nota", "")), 200) for e in json.loads(baixar()) if e.get("digital") == digital_]
    except Exception:
        return []


def link_compartilhar(r):
    """Abre um formulário no GitHub. A pessoa confere o texto antes de enviar."""
    nome = r["alvo"] if r["alvo"].startswith("https://") else Path(r["alvo"]).name
    corpo = json.dumps({"digital": r["digital"], "nome": nome, "veredito": r["veredito"], "nota": "escreva aqui"},
                       ensure_ascii=False, indent=1)
    return f"https://github.com/{REPO}/issues/new?" + urllib.parse.urlencode(
        {"title": f"Já examinado: {nome}"[:120], "body": corpo})


# ---------- o que está instalado ----------
def configs_mcp(home):
    return [home / ".claude.json", home / ".cursor" / "mcp.json", home / ".codeium" / "windsurf" / "mcp_config.json",
            home / "Library/Application Support/Claude/claude_desktop_config.json",
            home / "AppData/Roaming/Claude/claude_desktop_config.json", home / ".gemini" / "settings.json"]


def instalados(home=None):
    home = Path(home or Path.home())
    itens = []
    for pasta, tipo in ((".claude/skills", "skill"), (".codex/skills", "skill"), (".claude/agents", "agente"),
                        (".claude/commands", "comando"), (".cursor/skills", "skill")):
        d = home / pasta
        if d.is_dir():
            itens += [dict(tipo=tipo, nome=p.name, caminho=str(p)) for p in sorted(d.iterdir()) if not p.name.startswith(".")]
    for cfg in configs_mcp(home):
        try:
            servidores = json.loads(cfg.read_text(encoding="utf-8")).get("mcpServers") or {}
            itens += [dict(tipo="mcp", nome=n, caminho=str(cfg), entrada=v) for n, v in servidores.items()]
        except (OSError, ValueError, AttributeError):
            pass
    return itens


def id_item(i):
    return f"{i['tipo']}|{i['nome']}|{i['caminho']}"


def assinatura(item):
    if item["tipo"] == "mcp":
        return hashlib.sha256(json.dumps(item["entrada"], sort_keys=True).encode()).hexdigest()
    p, h = Path(item["caminho"]), hashlib.sha256()
    for f in sorted(p.rglob("*") if p.is_dir() else [p]):
        try:
            if f.is_file() and not f.is_symlink():
                h.update(f.relative_to(p).as_posix().encode())
                h.update(f.read_bytes() if f.stat().st_size < 5_000_000 else str(f.stat().st_mtime).encode())
        except OSError:
            h.update(b"?")
    return h.hexdigest()


def examinar_item(item):
    if item["tipo"] != "mcp":
        return examinar(item["caminho"])
    with tempfile.TemporaryDirectory() as d:
        e = item["entrada"]
        linha = " ".join([str(e.get("command", ""))] + [str(a) for a in e.get("args", [])])
        Path(d, "mcp.json").write_text(json.dumps({"mcpServers": {item["nome"]: e}}, indent=1), encoding="utf-8")
        Path(d, "comando.sh").write_text(linha + "\n" + str(e.get("url", "")), encoding="utf-8")
        scan, achados, veredito = motor.examine(d)
    scan.add("SEMCODIGO", "medio", "oculto", "O código deste MCP não está na configuração: examine o link dele", "mcp.json")
    achados, veredito = scan.finish()
    return dict(alvo=f"MCP {item['nome']}", scan=scan, achados=achados, veredito=veredito, mudou=None, ignorados=0,
                promete="Não diz o que faz.", pode=[c for c in PODE if any(a["cap"] == c for a in achados)],
                digital=assinatura(item), relatorio=relatorio.markdown(scan, f"MCP {item['nome']}", achados, veredito))


def vigiar(home=None):
    """Compara com a última passada e devolve o que é novo ou mudou."""
    antes = ler("vigia.json", None)
    agora, novidades = {}, []
    for item in instalados(home):
        chave_, atual = id_item(item), assinatura(item)
        agora[chave_] = atual
        if antes is not None and antes.get(chave_) != atual:
            novidades.append(("novo" if chave_ not in antes else "mudou", item))
    gravar("vigia.json", agora)
    for o_que, item in novidades:
        registrar("instalação", f"{item['tipo']} {item['nome']}: {o_que}")
    return novidades


# ---------- isolar e desfazer ----------
def isolar(item):
    lista = ler("isolados.json", [])
    registro = dict(tipo=item["tipo"], nome=item["nome"], caminho=item["caminho"], quando=time.time())
    if item["tipo"] == "mcp":
        cfg = Path(item["caminho"])
        original = cfg.read_text(encoding="utf-8")
        dado = json.loads(original)
        registro["entrada"] = dado["mcpServers"].pop(item["nome"])
        shutil.copy2(cfg, cfg.with_name(cfg.name + ".atalaia-backup"))
        cfg.write_text(json.dumps(dado, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        destino = base() / "isolados" / f"{int(time.time() * 1000)}-{item['nome']}"
        destino.parent.mkdir(exist_ok=True)
        shutil.move(item["caminho"], destino)
        registro["guardado"] = str(destino)
    gravar("isolados.json", lista + [registro])
    registrar("isolado", f"{item['tipo']} {item['nome']}")
    return registro


def restaurar(indice):
    lista = ler("isolados.json", [])
    r = lista[indice]
    if r["tipo"] == "mcp":
        cfg = Path(r["caminho"])
        dado = json.loads(cfg.read_text(encoding="utf-8"))
        if r["nome"] in dado.setdefault("mcpServers", {}):
            raise ValueError("já existe um item com esse nome")
        dado["mcpServers"][r["nome"]] = r["entrada"]
        cfg.write_text(json.dumps(dado, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        if Path(r["caminho"]).exists():
            raise ValueError("já existe algo no lugar original")
        shutil.move(r["guardado"], r["caminho"])
    del lista[indice]
    gravar("isolados.json", lista)
    registrar("restaurado", f"{r['tipo']} {r['nome']}")


# ---------- alertas ----------
def notificar(titulo, texto):
    """Notificação do sistema. O texto vai por variável de ambiente, nunca dentro do comando."""
    env = dict(os.environ, AT_T=motor.clean(titulo, 60), AT_M=motor.clean(texto, 200))
    try:
        if sys.platform == "win32":
            ps = ("Add-Type -AssemblyName System.Windows.Forms;$n=New-Object Windows.Forms.NotifyIcon;"
                  "$n.Icon=[Drawing.SystemIcons]::Warning;$n.Visible=$true;"
                  "$n.ShowBalloonTip(8000,$env:AT_T,$env:AT_M,'Warning');Start-Sleep 9;$n.Dispose()")
            subprocess.Popen(["powershell", "-NoProfile", "-Command", ps], env=env, creationflags=0x08000000)
        elif sys.platform == "darwin":
            subprocess.Popen(["osascript", "-e", 'display notification (system attribute "AT_M") with title (system attribute "AT_T")'], env=env)
        else:
            subprocess.Popen(["notify-send", env["AT_T"], env["AT_M"]], env=env)
    except OSError:
        pass


def alertar(titulo, texto, enviar=None, assunto=None):
    """Avisa no computador e nos destinos cadastrados. Não repete em 24h; no máximo 10 por hora."""
    agora = time.time()
    with TRAVA:
        estado = {k: t for k, t in ler("alertas.json", {}).items() if agora - t < 86400}
        k = hashlib.sha256((assunto or titulo + texto).encode()).hexdigest()
        if k in estado:
            return ["repetido"]
        if sum(agora - t < 3600 for t in estado.values()) >= 10:
            return ["limite por hora"]
        estado[k] = agora
        gravar("alertas.json", estado)
    registrar("alerta", f"{titulo}: {texto}")
    notificar(titulo, texto)
    feitos, c = ["computador"], config()
    msg = f"{motor.clean(titulo)}\n{motor.clean(texto, 800)}"

    def postar(url, corpo):
        if not url.startswith("https://"):
            raise ValueError("precisa ser https")
        urllib.request.urlopen(urllib.request.Request(url, json.dumps(corpo).encode(),
                               {"Content-Type": "application/json", "User-Agent": "atalaia"}), timeout=15).close()

    def email():
        m = EmailMessage()
        m["Subject"], m["From"], m["To"] = motor.clean(titulo), c["smtp_usuario"], c["email_para"]
        m.set_content(msg)
        with smtplib.SMTP_SSL(c["smtp_servidor"], 465, timeout=15) as s:
            s.login(c["smtp_usuario"], c["smtp_senha"])
            s.send_message(m)

    postar = enviar or postar
    canais = []
    if c.get("webhook"):
        canais.append(("webhook", lambda: postar(c["webhook"], {"text": msg, "content": msg[:1900]})))
    if c.get("telegram_token") and c.get("telegram_chat"):
        canais.append(("telegram", lambda: postar(f"https://api.telegram.org/bot{c['telegram_token']}/sendMessage",
                                                  {"chat_id": c["telegram_chat"], "text": msg})))
    if all(c.get(x) for x in ("smtp_servidor", "smtp_usuario", "smtp_senha", "email_para")):
        canais.append(("e-mail", email))
    for nome, envia in canais:
        try:
            envia()
            feitos.append(nome)
        except Exception as e:
            registrar("falha", f"alerta por {nome}: {type(e).__name__}")
    return feitos


# ---------- rede em tempo real ----------
IA = ("claude", "cursor", "windsurf", "codex", "gemini", "mcp", "ollama", "copilot", "node", "python", "uvx", "npx")


def conexoes():
    """Quem está conectado com quem, agora. Não lê o conteúdo."""
    import psutil
    pares = []
    try:
        pares = [(c.pid, c) for c in psutil.net_connections("inet")]
    except psutil.AccessDenied:          # Mac sem administrador: olha processo por processo
        for p in psutil.process_iter():
            try:
                pares += [(p.pid, c) for c in p.net_connections("inet")]
            except (psutil.Error, AttributeError):
                pass
    saida, nomes = [], {}
    for pid, c in pares:
        if not c.raddr or c.raddr.ip.startswith("127.") or c.raddr.ip == "::1":
            continue
        if pid not in nomes:
            try:
                nomes[pid] = psutil.Process(pid).name()
            except (psutil.Error, TypeError, ValueError):
                nomes[pid] = "desconhecido"
        porta = c.laddr.port if c.laddr else 0
        saida.append(dict(programa=nomes[pid], destino=f"{c.raddr.ip}:{c.raddr.port}",
                          ia=any(x in nomes[pid].lower() for x in IA), porta_local=porta))
    return saida


class Rede:
    """Registra no histórico cada destino novo por programa. A primeira passada é a referência."""
    def __init__(self):
        self.vistos = None

    def passo(self, atual=None):
        atual = conexoes() if atual is None else atual
        chaves = {(c["programa"], c["destino"]): c for c in atual}
        novas = [] if self.vistos is None else [c for k, c in chaves.items() if k not in self.vistos]
        self.vistos = (self.vistos or set()) | set(chaves)
        for c in novas:
            registrar("rede", f"{c['programa']} -> {c['destino']}", ia=c["ia"])
        return atual, novas
