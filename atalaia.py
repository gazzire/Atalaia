#!/usr/bin/env python3
"""Atalaia: avisa antes do perigo entrar. Sem argumentos abre a janela; com um alvo, roda no terminal."""
import sys, threading, time, webbrowser

import central, motor, relatorio

COR = {"VERDE": "#1a7f37", "AMARELO": "#9a6700", "VERMELHO": "#cf222e"}

SOBRE = """Atalaia: avisa antes do perigo entrar.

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

CAMPOS = [("webhook", "Webhook (n8n, Slack, Discord)"), ("telegram_token", "Telegram: token do bot"),
          ("telegram_chat", "Telegram: ID da conversa"), ("smtp_servidor", "E-mail: servidor SMTP (porta 465)"),
          ("smtp_usuario", "E-mail: usuário"), ("smtp_senha", "E-mail: senha de aplicativo"), ("email_para", "E-mail: enviar para")]


def limpo(md):
    """Tira os símbolos de formatação para mostrar na janela."""
    return "\n".join(l.lstrip("#").strip() if l.startswith("#") else l.replace("**", "") for l in md.splitlines())


def janela():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk

    class App(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Atalaia")
            self.geometry("940x680")
            self.atual, self.itens, self.rede, self.ocupado = None, [], central.Rede(), set()
            self.inicio()

        # ---- primeira tela: o comunicado ----
        def inicio(self):
            self.capa = ttk.Frame(self, padding=24)
            self.capa.pack(fill="both", expand=True)
            ttk.Button(self.capa, text="Começar", command=self.comecar).pack(side="bottom", pady=12)
            t = scrolledtext.ScrolledText(self.capa, wrap="word", font=("TkDefaultFont", 11), relief="flat", padx=16, pady=12)
            t.insert("1.0", SOBRE)
            t.configure(state="disabled")
            t.pack(fill="both", expand=True)

        def comecar(self):
            self.capa.destroy()
            abas = ttk.Notebook(self)
            abas.pack(fill="both", expand=True)
            for nome, monta in (("Examinar", self.aba_exame), ("Instalados", self.aba_instalados), ("Rede", self.aba_rede),
                                ("Histórico", self.aba_historico), ("Alertas", self.aba_alertas), ("Sobre", self.aba_sobre)):
                f = ttk.Frame(abas, padding=10)
                abas.add(f, text=nome)
                monta(f)
            abas.bind("<<NotebookTabChanged>>", lambda e: self.ver_historico())
            self.vigiar()
            self.olhar_rede()

        def fundo(self, nome, tarefa, depois):
            """Roda fora da janela para ela não travar. Uma tarefa de cada tipo por vez."""
            if nome in self.ocupado:
                return
            self.ocupado.add(nome)
            caixa = {}

            def roda():
                try:
                    caixa["ok"] = tarefa()
                except Exception as e:
                    caixa["erro"] = f"{type(e).__name__}: {motor.clean(str(e), 200)}"

            fio = threading.Thread(target=roda, daemon=True)
            fio.start()

            def confere():
                if fio.is_alive():
                    return self.after(150, confere)
                self.ocupado.discard(nome)
                depois(caixa.get("ok"), caixa.get("erro"))
            confere()

        def texto(self, pai, **kw):
            t = scrolledtext.ScrolledText(pai, wrap="word", **kw)
            t.configure(state="disabled")
            return t

        def escrever(self, t, conteudo):
            t.configure(state="normal")
            t.delete("1.0", "end")
            t.insert("1.0", conteudo)
            t.configure(state="disabled")

        # ---- exame ----
        def aba_exame(self, f):
            ttk.Label(f, text="Cole o link do GitHub ou escolha no computador. Nada é executado.").pack(anchor="w")
            linha = ttk.Frame(f)
            linha.pack(fill="x", pady=6)
            self.alvo = tk.StringVar()
            e = ttk.Entry(linha, textvariable=self.alvo)
            e.pack(side="left", fill="x", expand=True)
            e.bind("<Return>", lambda ev: self.examinar())
            ttk.Button(linha, text="Pasta", command=lambda: self.escolher(filedialog.askdirectory)).pack(side="left", padx=4)
            ttk.Button(linha, text="Arquivo", command=lambda: self.escolher(filedialog.askopenfilename)).pack(side="left")
            ttk.Button(linha, text="Examinar", command=self.examinar).pack(side="left", padx=4)
            self.faixa = tk.Label(f, text="", font=("TkDefaultFont", 12, "bold"), fg="white", pady=10, wraplength=880)
            self.faixa.pack(fill="x")
            barra = ttk.Frame(f)
            barra.pack(side="bottom", fill="x", pady=4)
            for rotulo, acao in (("Salvar relatório", self.salvar), ("Ignorar alarme falso", self.ignorar),
                                 ("Compartilhar com a comunidade", self.compartilhar)):
                ttk.Button(barra, text=rotulo, command=acao).pack(side="left", padx=2)
            self.saida = self.texto(f)
            self.saida.pack(fill="both", expand=True, pady=6)

        def escolher(self, dialogo):
            caminho = dialogo()
            if caminho:
                self.alvo.set(caminho)

        def examinar(self):
            alvo = self.alvo.get().strip()
            if not alvo or "exame" in self.ocupado:
                return
            self.atual = None
            self.faixa.configure(text="Examinando...", bg="#57606a")
            self.escrever(self.saida, "")

            def tarefa():
                r = central.examinar(alvo)
                r["comunidade"] = central.comunidade(r["digital"])
                return r
            self.fundo("exame", tarefa, self.mostrar)

        def mostrar(self, r, erro):
            if erro:
                self.faixa.configure(text="Exame não concluído. Não considere seguro.", bg=COR["VERMELHO"])
                return self.escrever(self.saida, erro)
            self.atual = r
            self.faixa.configure(text=f"{r['veredito']}: {relatorio.ADVICE[r['veredito']]}", bg=COR[r["veredito"]])
            o = ["PROMETE", f"  {r['promete']}", "", "PODE FAZER"]
            for c in r["pode"]:
                o += [f"  • {central.PODE[c][0]}", f"    O que fazer: {central.PODE[c][1]}"]
            if not r["pode"]:
                o.append("  Nada detectado no código ou nas instruções.")
            if r.get("comunidade"):
                o += ["", "JÁ EXAMINADO PELA COMUNIDADE (opinião, não garantia)"] + [f"  • {n}" for n in r["comunidade"]]
            if r["ignorados"]:
                o += ["", f"{r['ignorados']} achado(s) que você marcou como alarme falso não aparecem."]
            self.escrever(self.saida, "\n".join(o) + "\n\n" + "─" * 40 + "\nDETALHES\n\n" + limpo(r["relatorio"]))
            if r["veredito"] != "VERDE":
                self.avisar(f"Atalaia: {r['veredito']}", r["alvo"], r["veredito"] == "VERMELHO", r["digital"])

        def salvar(self):
            if not self.atual:
                return
            p = filedialog.asksaveasfilename(defaultextension=".md", initialfile="relatorio-atalaia.md")
            if p:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(self.atual["relatorio"])

        def ignorar(self):
            r = self.atual
            if not r or not r["achados"]:
                return
            n = simpledialog.askinteger("Alarme falso", "Número do achado (veja na lista):", parent=self,
                                        minvalue=1, maxvalue=len(r["achados"]))
            motivo = n and simpledialog.askstring("Alarme falso", "Por que é alarme falso?", parent=self)
            if motivo:
                central.ignorar(r["alvo"], r["achados"][n - 1], motivo)
                self.examinar()

        def compartilhar(self):
            if self.atual and messagebox.askyesno("Compartilhar", "Vai abrir o GitHub com o nome, o veredito e a impressão "
                                                  "digital. Nada é publicado até você confirmar lá. Abrir?"):
                webbrowser.open(central.link_compartilhar(self.atual))

        # ---- alertas ----
        def avisar(self, titulo, texto, janela_aberta, assunto=None):
            def depois(feito, erro):
                if janela_aberta and feito != ["repetido"]:
                    messagebox.showwarning(titulo, motor.clean(texto, 300))
            self.fundo(f"alerta{time.time()}", lambda: central.alertar(titulo, texto, assunto=f"{titulo}|{texto}|{assunto}"), depois)

        def aba_alertas(self, f):
            ttk.Label(f, text="Os alertas na tela e no computador já estão ligados.\nPara receber fora dele, preencha o destino.\n"
                              "As senhas ficam neste computador, em ~/.atalaia/config.json, sem criptografia.").pack(anchor="w")
            conf, self.vars = central.ler("config.json", {}), {}
            g = ttk.Frame(f)
            g.pack(fill="x", pady=10)
            for i, (k, rotulo) in enumerate(CAMPOS):
                ttk.Label(g, text=rotulo).grid(row=i, column=0, sticky="w", padx=4, pady=2)
                self.vars[k] = tk.StringVar(value=conf.get(k, ""))
                ttk.Entry(g, textvariable=self.vars[k], width=60, show="•" if ("senha" in k or "token" in k) else "").grid(row=i, column=1, sticky="we")
            ttk.Button(f, text="Salvar e testar", command=self.testar).pack(anchor="w")

        def testar(self):
            central.gravar("config.json", {k: v.get().strip() for k, v in self.vars.items()})
            self.fundo("teste", lambda: central.alertar("Atalaia", "Teste de alerta", assunto=f"teste{time.time()}"),
                       lambda r, erro: messagebox.showinfo("Alerta", erro or "Enviado por: " + ", ".join(r) +
                                                           "\nFalhas aparecem no Histórico."))

        # ---- instalados e vigilância ----
        def aba_instalados(self, f):
            ttk.Label(f, text="O que está instalado. O Atalaia avisa quando algo novo entra ou muda.").pack(anchor="w")
            barra = ttk.Frame(f)
            barra.pack(side="bottom", fill="x")
            for rotulo, acao in (("Atualizar", self.listar), ("Examinar", self.examinar_item),
                                 ("Isolar (desligar)", self.isolar), ("Desfazer isolamento", self.restaurar)):
                ttk.Button(barra, text=rotulo, command=acao).pack(side="left", padx=2, pady=4)
            self.lista = ttk.Treeview(f, columns=("tipo", "nome", "caminho"), show="headings")
            for c, w in (("tipo", 90), ("nome", 220), ("caminho", 560)):
                self.lista.heading(c, text=c.title())
                self.lista.column(c, width=w)
            self.lista.pack(fill="both", expand=True, pady=6)
            self.listar()

        def listar(self):
            self.itens = central.instalados()
            self.lista.delete(*self.lista.get_children())
            for i, item in enumerate(self.itens):
                self.lista.insert("", "end", iid=str(i), values=(item["tipo"], motor.clean(item["nome"]), item["caminho"]))

        def escolhido(self):
            s = self.lista.selection()
            return self.itens[int(s[0])] if s else None

        def examinar_item(self):
            item = self.escolhido()
            if item:
                self.fundo("item", lambda: central.examinar_item(item), self.mostrar_item)

        def mostrar_item(self, r, erro):
            if erro:
                return messagebox.showerror("Exame não concluído", erro)
            j = tk.Toplevel(self)
            j.title(f"{r['veredito']}: {r['alvo']}")
            t = self.texto(j, width=100, height=35)
            t.pack(fill="both", expand=True)
            self.escrever(t, limpo(r["relatorio"]))

        def isolar(self):
            item = self.escolhido()
            if item and messagebox.askyesno("Isolar", f"Desligar {item['tipo']} {motor.clean(item['nome'])}? Dá para desfazer.\n"
                                                      "Feche o assistente de IA antes."):
                try:
                    central.isolar(item)
                except Exception as e:
                    messagebox.showerror("Não foi possível isolar", str(e))
                self.listar()

        def restaurar(self):
            lista = central.ler("isolados.json", [])
            if not lista:
                return messagebox.showinfo("Isolados", "Nada isolado.")
            nomes = "\n".join(f"{i + 1}. {r['tipo']} {motor.clean(r['nome'])}" for i, r in enumerate(lista))
            n = simpledialog.askinteger("Desfazer", nomes + "\n\nQual número voltar?", parent=self, minvalue=1, maxvalue=len(lista))
            if n:
                try:
                    central.restaurar(n - 1)
                except Exception as e:
                    messagebox.showerror("Não foi possível desfazer", str(e))
                self.listar()

        def vigiar(self):
            def tarefa():
                return [(o, i, central.examinar_item(i)["veredito"]) for o, i in central.vigiar()]

            def depois(novidades, erro):
                if novidades:
                    self.listar()
                    for o_que, item, veredito in novidades:
                        self.avisar(f"Atalaia: {item['tipo']} {o_que}", f"{item['nome']} ({veredito})",
                                    veredito == "VERMELHO", time.time())
            self.fundo("vigia", tarefa, depois)
            self.after(30_000, self.vigiar)

        # ---- rede ----
        def aba_rede(self, f):
            ttk.Label(f, text="Conexões agora. Mostra quem fala com quem, não o conteúdo. Conexões muito rápidas podem escapar. "
                              "Programas ligados a IA aparecem primeiro.", wraplength=880).pack(anchor="w")
            self.tab_rede = ttk.Treeview(f, columns=("programa", "destino", "ia"), show="headings")
            for c, t, w in (("programa", "Programa", 260), ("destino", "Destino", 400), ("ia", "Ligado a IA?", 120)):
                self.tab_rede.heading(c, text=t)
                self.tab_rede.column(c, width=w)
            self.tab_rede.pack(fill="both", expand=True, pady=6)

        def olhar_rede(self):
            def depois(r, erro):
                self.tab_rede.delete(*self.tab_rede.get_children())
                if erro:
                    return self.tab_rede.insert("", "end", values=("Sem acesso à rede", erro, ""))
                atual, novas = r
                for c in sorted(atual, key=lambda c: (not c["ia"], c["programa"])):
                    self.tab_rede.insert("", "end", values=(motor.clean(c["programa"]), c["destino"], "sim" if c["ia"] else ""))
                for c in novas:   # programa ligado a IA falando por porta que não é a da web
                    if c["ia"] and c["destino"].rsplit(":", 1)[1] not in ("80", "443", "53"):
                        self.avisar("Atalaia: conexão incomum", f"{c['programa']} -> {c['destino']}", False)
            self.fundo("rede", self.rede.passo, depois)
            self.after(5_000, self.olhar_rede)

        # ---- histórico e sobre ----
        def aba_historico(self, f):
            ttk.Label(f, text="Últimos 30 dias, guardados só neste computador.").pack(anchor="w")
            ttk.Button(f, text="Apagar histórico", command=self.limpar).pack(side="bottom", anchor="w")
            self.hist = self.texto(f)
            self.hist.pack(fill="both", expand=True, pady=6)

        def ver_historico(self):
            h = central.ler("historico.json", [])
            self.escrever(self.hist, "\n".join(f"{time.strftime('%d/%m %H:%M:%S', time.localtime(e['quando']))}  "
                                               f"{e['tipo']:<11} {e['texto']}" for e in reversed(h)) or "Vazio.")

        def limpar(self):
            if messagebox.askyesno("Histórico", "Apagar tudo?"):
                central.apagar_historico()
                self.ver_historico()

        def aba_sobre(self, f):
            t = self.texto(f)
            t.pack(fill="both", expand=True)
            self.escrever(t, SOBRE)

    return App()


def terminal(alvo):
    try:
        r = central.examinar(alvo)
    except Exception as e:
        print(f"ERRO: exame não concluído ({motor.clean(str(e), 300)}). Não considere o alvo seguro.", file=sys.stderr)
        return 3
    print(r["relatorio"])
    return {"VERDE": 0, "AMARELO": 1, "VERMELHO": 2}[r["veredito"]]


if __name__ == "__main__":
    if "--versao" in sys.argv:            # usado para conferir o instalável
        import tkinter, psutil  # noqa
        sys.exit(0)
    if "--mcp" in sys.argv:
        import mcp_servidor
        sys.exit(mcp_servidor.main())
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.exit(terminal(sys.argv[1]))
    janela().mainloop()
