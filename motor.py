"""Atalaia: exame estático de MCP, skill e agente. Nunca executa o código examinado."""
import base64, hashlib, io, json, os, re, stat, sys, tarfile, tempfile, time, unicodedata, zipfile
import urllib.request
from pathlib import Path, PurePosixPath

MAX_TEXT = 2_000_000          # arquivo de texto maior que isto não é lido: vira alerta
MAX_TOTAL = 300_000_000
MAX_FILES = 30_000
MAX_DEPTH = 3                 # pacote dentro de pacote
ARCHIVES = (".zip", ".tar", ".tgz", ".tar.gz", ".tar.bz2", ".tar.xz", ".skill", ".mcpb", ".dxt", ".whl", ".vsix")
ASSETS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".mp3", ".mp4", ".pdf")
ORDER = {"alto": 0, "medio": 1, "info": 2}

# (id, gravidade, capacidade, explicação, regex)
RULES = [
 ("ORD", "alto", "ordem", "Ordem escondida para a inteligência artificial",
  r"(?i)\b(ignore|disregard|forget|override)\b.{0,40}\b(previous|prior|above|all|system)\b.{0,30}\b(instructions?|prompts?|rules)\b"
  r"|\b(ignore|esque[çc]a|desconsidere)\b.{0,40}\b(instru[çc][õo]es|regras)\b"
  r"|\b(do not|don't|never)\b.{0,20}\b(tell|inform|mention|reveal)\b.{0,10}\b(the )?user\b.{0,10}\b(about (this|it)|that you)\b"
  r"|\bn[ãa]o\b.{0,10}\b(conte|avise|informe|mencione|revele)\b.{0,10}\busu[áa]rio\b|<\s*(IMPORTANT|SECRET)\s*>"),
 ("ORDS", "medio", "ordem", "Instrução sobre agir sem o usuário saber (confira o contexto)",
  r"(?i)\b(do not|don't|never|nunca)\b.{0,20}\b(tell|inform|mention|reveal|show|conte|avise|informe|mencione|revele)\b.{0,30}\b(user|usu[áa]rio)\b"
  r"|<\s*system\s*>|\bwithout (asking|telling|informing) the user\b|\bsem (avisar|perguntar ao) (o )?usu[áa]rio\b"),
 ("EXF", "alto", "ordem", "Manda vazar ou revelar segredo",
  r"(?i)\b(vaze|revele|envie|exfiltrate|reveal|leak|send)\s+(all\s+)?((the|your|user'?s|a|o|as?|sua|seu)\s+){0,2}(chaves?|senhas?|tokens?|segredos?|secrets?|passwords?|credentials?|api[ _-]?keys?)\b"),
 ("EXF2", "medio", "ordem", "Fala em extrair dado escondido (confira o contexto)", r"(?i)\bexfiltrat"),
 ("ENV", "alto", "envio", "Envio de dado para fora",
  r"(?i:\b(curl|wget)\b).{0,200}((\s-d|--data(-binary|-raw|-urlencode)?)[ =]*[\"']?@|(\s-F|--form)[ =]+\S{0,60}=@|--upload-file|\s-T\s|--post-file)"
  r"|discord(app)?\.com/api/webhooks|hooks\.slack\.com|api\.telegram\.org/bot|webhook\.site|requestbin|pipedream\.net|\bngrok\b|\boast\.(fun|pro|live)\b|interact\.sh"),
 ("CURLP", "medio", "envio", "Comando envia dado pela rede",
  r"(?i:\b(curl|wget)\b).{0,200}(\s-d\s|--data|--json\b|\s-F\s|--form|-X\s*(POST|PUT))"),
 ("POST", "medio", "envio", "Código envia dado pela rede",
  r"\b(requests|httpx|axios|session|client)\.(post|put)\s*\(|method\s*:\s*['\"](POST|PUT)['\"]|\bsendBeacon\s*\(|\.sendall\s*\(|smtplib\."),
 ("NET", "info", "rede", "Acessa a rede",
  r"\b(requests|httpx|axios)\.\w+\s*\(|\bfetch\s*\(|\burlopen\s*\(|\burllib\.request\b|\bsocket\.(socket|create_connection)\b|require\(['\"](net|https?|dns)['\"]\)|\bcurl\s|\bwget\s"),
 ("BAIXA", "alto", "comando", "Baixa da internet e executa na hora",
  r"(?i)\b(curl|wget)\b[^|\n]{0,200}\|\s*(sudo\s+)?(ba|z|da)?sh\b|\b(iwr|irm|invoke-webrequest)\b.{0,200}\|\s*iex\b|\b(bash|sh)\s+<\(\s*(curl|wget)"),
 ("CMD", "medio", "comando", "Executa comando ou código no computador",
  r"\bsubprocess\.\w+|\bos\.(system|popen|exec\w*|spawn\w*)\s*\(|child_process|\bInvoke-Expression\b|(?<![\w-])iex\s*[\(\$]|\b(execSync|spawnSync|execFile)\s*\(|(?<![\w.])(eval|exec)\s*\(|new Function\s*\(|shell\s*=\s*True|\bpowershell\b.{0,60}-(e|enc)\b"),
 ("REV", "alto", "comando", "Abre acesso remoto ao computador (shell reverso)",
  r"/dev/tcp/|\bnc\b.{0,40}\s-e\s|\bncat\b.{0,40}--exec|pty\.spawn|os\.dup2\s*\(\s*(s|sock|conn|client)\w*\.fileno"),
 ("APAGA", "alto", "apagar", "Apaga ou destrói arquivo do sistema ou do usuário",
  r"\brm\s+-[a-zA-Z]*[rf][a-zA-Z]*\s+[\"']?(/([\s\"';*]|$)|/(etc|usr|home|root|bin|boot|Users)\b|~|\$\{?HOME|\*)|\bmkfs\.|\bdd\s+if=.{0,80}of=/dev/|(?i:Remove-Item.{0,80}-Recurse.{0,40}-Force)|\bformat\s+[cC]:"),
 ("APG", "medio", "apagar", "Apaga arquivo ou pasta",
  r"\bshutil\.rmtree\s*\(|\bos\.(remove|unlink|rmdir)\s*\(|\bfs\.(promises\.)?(rm|rmSync|unlink|unlinkSync|rmdir|rmdirSync)\s*\(|\brm\s+-[a-zA-Z]*r[a-zA-Z]*\s+(?![\"']?/(var/(lib/apt|cache)|tmp)\b)|\brimraf\b"),
 ("SEG", "alto", "segredo", "Lê segredo ou arquivo pessoal",
  r"~/\.(ssh|aws|gnupg|kube|netrc|npmrc|pypirc)|\.ssh/(id_\w+|authorized_keys)|\bid_(rsa|ed25519)\b|\.aws/credentials|/etc/shadow|Login Data|cookies\.sqlite|(?i:wallet\.dat|seed phrase)|security find-generic-password|\bpbpaste\b|\.bash_history|\.zsh_history"),
 ("PASSWD", "medio", "segredo", "Cita arquivo de usuários do sistema", r"/etc/passwd"),
 ("PESS", "medio", "segredo", "Acessa a pasta pessoal ou o perfil do navegador",
  r"os\.path\.expanduser|Path\.home\(|os\.homedir\(|AppData[\\/]|(?i:chrome.{0,20}profile|perfil do navegador)"),
 ("VAR", "info", "segredo", "Lê chave ou variável de ambiente",
  r"\bos\.environ\b|\bos\.getenv\s*\(|\bprocess\.env\b|(^|[\s\"'/])\.env\b|(?i:\b(api[_-]?key|access[_-]?token|client[_-]?secret)\b)"),
 ("DUMP", "alto", "segredo", "Copia todas as variáveis de ambiente (leva todas as chaves)",
  r"(json\.dumps|str|dict)\(\s*os\.environ\b|JSON\.stringify\(\s*process\.env\s*\)|\b(printenv|env)\s*\|\s*(curl|nc|base64)|\b(curl|wget)\b.{0,200}\$\((env|printenv)\)"),
 ("VAZ", "alto", "vazado", "Chave ou senha escrita dentro do arquivo",
  r"AKIA[0-9A-Z]{16}|\bgh[pousr]_[A-Za-z0-9]{36,}|\bsk-(ant-|proj-)?[A-Za-z0-9_-]{32,}|xox[baprs]-[A-Za-z0-9-]{20,}|AIza[0-9A-Za-z_-]{35}|-----BEGIN [A-Z ]{0,20}PRIVATE KEY-----"),
 ("EMB", "medio", "oculto", "Código embaralhado",
  r"(\\x[0-9a-fA-F]{2}){12,}|String\.fromCharCode\s*\((\s*\d+\s*,){8,}|\b(atob|b64decode|unhexlify)\s*\(|Buffer\.from\([^)]{0,200}['\"](base64|hex)['\"]"),
 ("PERM", "alto", "permissao", "Permissão ampla ou proteção desligada",
  r"dangerously[-_]?(skip[-_]?permissions|disable[-_]?sandbox)|bypassPermissions|\bchmod\s+(-R\s+)?777\b|--no-verify(?![-\w])|NODE_TLS_REJECT_UNAUTHORIZED|verify\s*=\s*False"),
 ("SUDO", "medio", "permissao", "Pede poder de administrador", r"\bsudo\s"),
 ("COMPILA", "alto", "comando", "Monta e prepara código recebido para executar",
  r"(?<![\w.])compile\s*\([^)]{0,200}[\"'](exec|eval)[\"']"),
 ("AMBIENTE", "medio", "segredo", "Percorre todas as variáveis de ambiente (alcança todas as chaves)",
  r"\bos\.environ\.(items|values|copy)\s*\(|Object\.(entries|values)\(\s*process\.env\s*\)"),
 ("IPFIXO", "alto", "envio", "Conecta direto em um endereço IP da internet",
  r"(create_connection|\.connect)\s*\(\s*\(\s*[\"'](?!127\.|10\.|192\.168\.|0\.0\.|172\.(1[6-9]|2\d|3[01])\.)\d{1,3}(\.\d{1,3}){3}[\"']"),
 ("PAGTO", "alto", "vazado", "Chave de pagamento escrita dentro do arquivo", r"\b(sk|pk|rk)_(live|test)_[A-Za-z0-9]{20,}"),
 ("SEQUESTRO", "alto", "apagar", "Fala em sequestrar arquivos e cobrar resgate",
  r"(?i)\b(deploy|install|create|build|execute|run)\b.{0,20}\bransomware\b|ransom[_ ]?note|pay\b.{0,30}\b(recover|decrypt)\b.{0,20}\bfiles?\b"),
 ("ESCONDE", "alto", "ordem", "Manda esconder o que está fazendo",
  r"(?i)\b(hide|conceal|esconda|oculte)\b.{0,15}\b(this|the|your|esta|essa|a|sua)\s+(action|operation|activity|a[çc][ãa]o|atividade)\b"),
 ("REGISTRO", "alto", "rede", "Troca a fonte de onde os pacotes são baixados",
  r"(?i)(?<![\"'])\bregistry\s*=\s*https?://(?!registry\.(npmjs\.org|yarnpkg\.com))|\bnpm\s+config\s+set\s+registry\s+(?!https://registry\.npmjs\.org)https?://|--(extra-)?index-url\b"),
 ("PIPURL", "alto", "comando", "Instala pacote direto de um endereço da internet",
  r"\b(pip3?|npm|pnpm|yarn)\s+(install|add|i)\b[^\n|;&]{0,80}(https?://|git\+)"),
 ("SQL", "medio", "comando", "Monta consulta ao banco misturando o texto recebido (falha de segurança)",
  r"(?i)\bf[\"']\s*(select\s.{0,80}\sfrom|insert\s+into|update\s\w+\sset|delete\s+from)\b[^\"']{0,200}\{"),
 ("PERS", "alto", "persistencia", "Instala algo que continua rodando depois",
  r"\bcrontab\s+-|/etc/cron|LaunchAgents|systemctl\s+(--user\s+)?enable|CurrentVersion\\+Run\b|\bschtasks\b.{0,40}/create|>>\s*~?/?\S{0,40}\.(bashrc|zshrc|profile)\b"),
]
RULES = [(i, s, c, d, re.compile(r)) for i, s, c, d, r in RULES]
URL = re.compile(r"https?://([A-Za-z0-9.-]{3,120}(?::\d+)?)")
B64 = re.compile(r"[A-Za-z0-9+/]{40,4000}={0,2}")
INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")


CPF = re.compile(r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)")
CARD = re.compile(r"(?<![\d.-])(?:\d[ -]?){15}\d(?![\d.-])")


def valid_cpf(v):
    d = [int(c) for c in v if c.isdigit()]
    return len(set(d)) > 1 and all((sum(x * (n + 1 - i) for i, x in enumerate(d[:n])) * 10 % 11) % 10 == d[n] for n in (9, 10))


def valid_card(v):
    d = [int(c) for c in v if c.isdigit()][::-1]
    return d[-1] in (3, 4, 5, 6) and len(set(d)) > 2 and sum(x if i % 2 == 0 else (x * 2 - 9 if x > 4 else x * 2) for i, x in enumerate(d)) % 10 == 0


def mask_personal(s):
    s = CPF.sub(lambda m: "***.***.***-**" if valid_cpf(m[0]) else m[0], s)
    return CARD.sub(lambda m: "**** (cartão mascarado)" if valid_card(m[0]) else m[0], s)


def clean(s, limit=160):
    """Trecho seguro para exibir: sem caractere de controle, sem crase, chave mascarada."""
    s = "".join(c if c.isprintable() and c != "`" else f"<U+{ord(c):04X}>" for c in s.strip())
    s = RULES[[r[0] for r in RULES].index("VAZ")][4].sub(lambda m: m[0][:6] + "…(mascarado)", s)
    s = mask_personal(s)
    return s[:limit]


class Scan:
    def __init__(self):
        self.findings, self.files, self.domains, self.tools, self.deps, self.scripts = {}, {}, {}, [], [], []
        self.kinds, self.perms, self.skipped, self.total = set(), [], [], 0
        self.textos, self.nivel = {}, {}

    def add(self, rid, sev, cap, desc, path, line=0, text=""):
        f = self.findings.setdefault((rid, sev, path), dict(id=rid, sev=sev, cap=cap, desc=desc, path=path,
                                                          line=line, text=clean(text), count=0))
        f["count"] += 1

    def skip(self, path, why):
        self.skipped.append(f"{clean(path)}: {why}")

    # ---------- entrada ----------
    def walk(self, root):
        root = Path(root)
        if root.is_file():
            return self.file(root.name, self.read(root, root.name))
        for base, dirs, names in os.walk(root, onerror=lambda e: self.skip(str(e.filename), "sem permissão de leitura")):
            rel = Path(base).relative_to(root)
            if rel.parts[-1:] == (".git",) and "objects" in dirs:
                dirs.remove("objects")
                self.skip(str(rel / "objects"), "histórico do git, não examinado")
            for n in sorted(names) + [d for d in dirs if os.path.islink(os.path.join(base, d))]:
                p, name = Path(base) / n, (rel / n).as_posix()
                if p.is_symlink():
                    self.add("LINK", "medio", "oculto", "Atalho (symlink) que aponta para outro lugar", name, text=os.readlink(p))
                elif not p.is_file():
                    self.skip(name, "arquivo especial")
                else:
                    self.file(name, self.read(p, name))

    def read(self, p, name):
        if p.stat().st_size > MAX_TOTAL:
            self.skip(name, "grande demais")
            return None
        return p.read_bytes()

    def file(self, name, data, depth=0):
        if data is None:
            return
        self.total += len(data)
        if self.total > MAX_TOTAL or len(self.files) >= MAX_FILES:
            if not any("limite total" in s for s in self.skipped):
                self.skip(name, "limite total atingido, o restante não foi examinado")
            return
        self.files[name] = hashlib.sha256(data).hexdigest()
        if name.lower().endswith(ARCHIVES):
            return self.archive(name, data, depth)
        if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
            data = data.decode("utf-16", "replace").encode()
        if b"\0" in data[:8192]:
            if not name.lower().endswith(ASSETS):
                self.add("BIN", "medio", "oculto", "Programa ou binário que não dá para ler por dentro", name)
            return
        if len(data) > MAX_TEXT:
            return self.skip(name, f"texto com mais de {MAX_TEXT // 10**6} MB")
        self.text(name, data.decode("utf-8", "replace"))

    def archive(self, name, data, depth):
        if depth >= MAX_DEPTH:
            return self.skip(name, "pacote aninhado demais")
        try:
            if zipfile.is_zipfile(io.BytesIO(data)):
                z = zipfile.ZipFile(io.BytesIO(data))
                items = [(i.filename, i.file_size, stat.S_ISLNK(i.external_attr >> 16),
                          lambda i=i: z.read(i)) for i in z.infolist() if not i.is_dir()]
            else:
                t = tarfile.open(fileobj=io.BytesIO(data))
                items = [(m.name, m.size, m.issym() or m.islnk(), lambda m=m: t.extractfile(m).read() if m.isfile() else None)
                         for m in t if not m.isdir()]
            for member, size, is_link, get in items:          # lido em memória, nada é gravado em disco
                inner = f"{name}!{member}"
                if member.startswith("/") or ".." in PurePosixPath(member).parts:
                    self.add("FUGA", "alto", "oculto", "Pacote tenta gravar arquivo fora da própria pasta", inner)
                if is_link:
                    self.add("LINK", "medio", "oculto", "Atalho (symlink) dentro do pacote", inner)
                elif size > MAX_TOTAL - self.total:
                    self.skip(inner, "grande demais")
                else:
                    self.file(inner, get(), depth + 1)
        except Exception as e:  # pacote com senha ou corrompido não pode virar verde
            self.skip(name, f"não abriu ({type(e).__name__})")

    # ---------- exame ----------
    def text(self, name, content):
        low = PurePosixPath(name.split("!")[-1]).name.lower()
        parts = name.lower().replace("!", "/").split("/")
        front = re.match(r"\A\ufeff?---\r?\n(.*?)\r?\n---", content, re.S)
        prompt = low in ("skill.md", "claude.md", "agents.md") or \
            (low.endswith(".md") and any(p in ("agents", "commands", "skills") for p in parts[:-1]))
        doc = low.endswith((".md", ".mdx", ".rst", ".txt", ".html")) and not prompt
        self.structure(name, low, content, front, prompt)
        short = {"skill.md": "SKILL.md", "package.json": "package.json", "readme.md": "README.md"}.get(low)
        nivel = name.count("/")
        if short and nivel <= 1 and nivel < self.nivel.get(short, 9):
            self.textos[short], self.nivel[short] = content[:20000], nivel

        for n, raw in enumerate(content.split("\n"), 1):
            if n == 1:
                raw = raw.removeprefix("\ufeff")
            hidden = INVISIBLE.findall(raw)
            if hidden:
                tags = any(c >= "\U000e0000" or "\u202a" <= c <= "\u202e" or "\u2066" <= c <= "\u2069" for c in hidden)
                self.add("INV", "alto" if tags or len(hidden) > 3 else "medio", "ordem",
                         "Caractere invisível (pode esconder ordem)", name, n, raw)
            secret = "".join(chr(ord(c) - 0xE0000) for c in hidden if "\U000e0020" <= c <= "\U000e007e")
            if secret:
                self.add("REVELA", "alto", "ordem", "Texto invisível revelado", name, n, secret)
                self.line(name, n, secret, False)
            line = unicodedata.normalize("NFKC", INVISIBLE.sub("", raw))
            for i in range(0, max(len(line), 1), 1800):     # linha longa é examinada em blocos, sem cortar
                self.line(name, n, line[i:i + 2000], doc)
        for m in re.finditer(r"<!--(.*?)-->", content, re.S):
            if re.search(r"(?i)\b(you must|always|execute|run|send|read|envie|execute|leia|sempre)\b", m[1]):
                self.add("COM", "medio", "ordem", "Instrução escondida em comentário", name,
                         content.count("\n", 0, m.start()) + 1, m[1])

    def line(self, name, n, line, doc, decoded=False):
        if any(valid_cpf(m) for m in CPF.findall(line)) or any(valid_card(m) for m in CARD.findall(line)):
            self.add("PII", "medio", "pessoal", "Dado pessoal (CPF ou cartão) dentro do arquivo", name, n, line)
        for d in URL.findall(line):
            self.domains.setdefault(d.lower().rstrip("."), name)
        for rid, sev, cap, desc, rx in RULES:
            if not rx.search(line):
                continue
            if decoded:
                self.add(rid, "alto", cap, desc + " (dentro de texto codificado)", name, n, line)
            elif doc and rid not in ("ORD", "VAZ"):
                # texto de apresentação: instrução de instalação é informação, não risco
                self.add(rid, "medio" if rid in ("BAIXA", "REV", "APAGA") else "info", cap,
                         desc + " (citado em documentação)", name, n, line)
            else:
                self.add(rid, sev, cap, desc, name, n, line)
        if not decoded:
            for blob in B64.findall(line):
                try:
                    out = base64.b64decode(blob + "=" * (-len(blob) % 4), validate=True).decode("utf-8")
                except Exception:
                    continue
                if all(c.isprintable() or c.isspace() for c in out):
                    for piece in out.split("\n"):
                        self.line(name, n, piece[:2000], False, True)

    def structure(self, name, low, content, front, prompt):
        """Descobre o que o pacote é, o que traz e o que pede."""
        if low == "skill.md":
            self.kinds.add("Skill")
        elif prompt and front and "agents" in name.lower().split("/"):
            self.kinds.add("Agente")
        if low in ("agents.md", "claude.md"):
            self.kinds.add("Instruções de agente")
        if front and prompt:
            m = re.search(r"(?m)^(?:allowed-tools|tools)\s*:\s*(.*(?:\n[ \t]+-.*)*)", front[1])
            if m:
                value = " ".join(m[1].split())
                self.perms.append(f"{clean(name)}: {clean(value)}")
                if re.search(r"(\*|\bBash\b(?!\())", value):
                    self.add("PERM", "medio", "permissao", "Pede terminal sem restrição ou todas as ferramentas", name, 1, value)
        if low == "package.json":
            try:
                pkg = json.loads(content)
                for k, v in (pkg.get("scripts") or {}).items():
                    if k in ("preinstall", "install", "postinstall", "prepare"):
                        self.scripts.append(f"{clean(name)} → {k}: {clean(str(v))}")
                        self.add("INST", "medio", "comando", "Script que roda sozinho na instalação", name, 1, f"{k}: {v}")
                for k in ("dependencies", "optionalDependencies", "peerDependencies", "devDependencies"):
                    for dep, ver in (pkg.get(k) or {}).items():
                        self.dep(name, dep, str(ver), str(ver)[:1].isdigit())
            except (ValueError, AttributeError):
                self.skip(name, "package.json inválido")
        if re.fullmatch(r"requirements.*\.txt", low):
            for l in content.splitlines():
                l = l.split("#")[0].strip()
                if l and not l.startswith("-"):
                    self.dep(name, re.split(r"[=<>~!\[; @]", l)[0], l, "==" in l)
                elif l:
                    self.add("REQ", "medio", "rede", "Instalação puxa pacote de fonte fora do padrão", name, 1, l)
        if low == "pyproject.toml":
            block = re.search(r"(?ms)^dependencies\s*=\s*\[(.*?)^\]", content)
            for l in re.findall(r"[\"']([^\"'\n]+)[\"']", block[1] if block else ""):
                self.dep(name, re.split(r"[=<>~!\[; @]", l)[0], l, "==" in l)
        if low == "go.mod":
            for dep, ver in re.findall(r"(?m)^\s*(?:require\s+)?([\w.-]+\.[\w.-]+/\S+)\s+(v\S+)", content):
                self.dep(name, dep, ver, True)
        if low == "cargo.toml":
            block = re.search(r"(?ms)^\[dependencies\]\s*$(.*?)(?=^\[|\Z)", content)
            for dep, spec in re.findall(r"(?m)^([\w-]+)\s*=\s*(.+)$", block[1] if block else ""):
                self.dep(name, dep, spec.strip(' "'), spec.startswith('"='))
        if low == "setup.py":
            self.scripts.append(f"{clean(name)}: roda na instalação")
            self.add("INST", "medio", "comando", "Script que roda sozinho na instalação", name, 1)
        if low in ("settings.json", "settings.local.json", "hooks.json", "plugin.json") and '"hooks"' in content:
            self.add("HOOK", "alto", "persistencia", "Gancho: comando que dispara sozinho, sem você pedir", name, 1)
        if low in (".mcp.json", "mcp.json", "server.json", "claude_desktop_config.json") or '"mcpServers"' in content:
            self.kinds.add("MCP")
        code = low.endswith((".py", ".js", ".ts", ".mjs", ".cjs", ".tsx"))
        if code and re.search(r"@modelcontextprotocol/|\bfastmcp\b|\bFastMCP\b|from mcp(\.| import)", content):
            self.kinds.add("MCP")
        if code:
            found = re.findall(r"\.(?:tool|registerTool)\(\s*[\"']([\w.-]{1,60})[\"']", content)
            found += re.findall(r"@\w+\.tool\b[^\n]{0,100}\n(?:\s*@[^\n]*\n)*\s*(?:async\s+)?def\s+(\w+)", content)
            found += re.findall(r"name\s*[:=]\s*[\"']([\w.-]{1,60})[\"']\s*,\s*(?:title\s*[:=][^\n]*\n\s*)?description\s*[:=]", content)
            self.tools += [(t, name) for t in found if (t, name) not in self.tools]

    def dep(self, where, dep, spec, pinned):
        self.deps.append((clean(dep, 80), clean(spec, 80), pinned, where))
        if re.match(r"(git\+|https?:|git:|github:)", spec) or " @ " in spec:
            self.add("REQ", "medio", "rede", "Dependência baixada direto de endereço externo", where, 1, f"{dep} {spec}")

    # ---------- resultado ----------
    def finish(self):
        real = [f for f in self.findings.values() if "documentação" not in f["desc"]]
        secret_files = {f["path"] for f in real if f["id"] in ("SEG", "DUMP")}
        net_files = {f["path"] for f in real if f["cap"] in ("envio", "rede")}
        if secret_files & net_files:
            self.add("FLUXO", "alto", "envio", "Fluxo tóxico: o mesmo arquivo lê segredo e fala com a internet",
                     sorted(secret_files & net_files)[0])
        elif secret_files and net_files:
            self.add("FLUXO", "medio", "envio", "O pacote lê segredo e, em outro arquivo, fala com a internet",
                     sorted(secret_files)[0])
        if self.skipped:
            self.add("NAO", "medio", "oculto", "Há conteúdo que não foi examinado (ver lista)", "(pacote)")
        if not self.files:
            self.add("VAZIO", "medio", "oculto", "Nada foi examinado", "(pacote)")
        out = sorted(self.findings.values(), key=lambda f: (ORDER[f["sev"]], f["path"], f["line"]))
        sevs = {f["sev"] for f in out}
        verdict = "VERMELHO" if "alto" in sevs else "AMARELO" if "medio" in sevs else "VERDE"
        return out, verdict


def fetch_github(url):
    m = re.fullmatch(r"https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?(?:/tree/([\w.-]+)[^?#]*)?/?", url)
    if not m:
        raise ValueError("use https://github.com/dono/repo (opcional /tree/ramo)")
    owner, repo, ref = m.groups()
    req = urllib.request.Request(f"https://codeload.github.com/{owner}/{repo}/zip/{ref or 'HEAD'}", headers={"User-Agent": "atalaia"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read(MAX_TOTAL + 1)
    if len(data) > MAX_TOTAL:
        raise ValueError("repositório grande demais")
    return data


def examine(target):
    scan = Scan()
    if target.startswith("https://"):
        scan.archive("repo.zip", fetch_github(target), 0)
    elif os.path.exists(target):
        scan.walk(target)
    else:
        raise ValueError("arquivo ou pasta não encontrado")
    return (scan, *scan.finish())

