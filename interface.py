# interface.py
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from functools import partial

import ttkbootstrap as tb
from ttkbootstrap.dialogs import Messagebox
from ttkbootstrap.style import ThemeDefinition

from caminhos import pasta_base, pasta_saida
from funcoes_excel import salvar_excel
from funcoes_graficos import gerar_graficos
from funcoes_missoes import MISSOES, PONTOS_MAXIMOS, eh_radio, pontos_max_missao

FONTE = "Segoe UI"

# Tema verde "floresta" para a temporada BIOGLOW
TEMA_BIOGLOW = ThemeDefinition(
    name="bioglow",
    themetype="dark",
    colors={
        "primary": "#2fbf71",
        "secondary": "#34463d",
        "success": "#3ddc84",
        "info": "#4cc9e0",
        "warning": "#f2b134",
        "danger": "#ef5b50",
        "light": "#dfeae4",
        "dark": "#0d1612",
        "bg": "#131e19",
        "fg": "#e8f1ec",
        "selectbg": "#2a4a3b",
        "selectfg": "#ffffff",
        "border": "#2a3a32",
        "inputfg": "#e8f1ec",
        "inputbg": "#1b2a23",
        "active": "#22332b",
    },
)


class _Snapshot:
    """Cópia dos dados para exportar em segundo plano sem mexer nos widgets."""

    def __init__(self, linhas):
        self._linhas = linhas

    def coletar_dados_para_exportacao(self):
        return self._linhas


class TabelaPontuacao:
    def __init__(self, max_starts=50):
        self.max_starts = max_starts
        self.starts_data = {}          # {start: {missao: [ {conclui, errou, pontos, codigo} ]}}
        self.mission_blocks = {}       # widgets de cada missão
        self._carregando = False       # bloqueia gravação enquanto preenchemos os widgets
        self._ocupado = False          # exportação em andamento
        self._tocados = set()          # starts em que o usuário já marcou algo
        self._totais = {}              # {start: pontos} para a lista lateral
        self._cache_lista = {}
        self._colunas = 0
        self._job_status = None
        self._sel_guard = False

        # ---------- janela e tema ----------
        self.janela = tb.Window(themename="darkly")
        self.estilo = self.janela.style
        self.estilo.register_theme(TEMA_BIOGLOW)
        self.estilo.theme_use("bioglow")
        self.estilo.configure(".", font=(FONTE, 10))
        self.estilo.configure("success.Treeview.Heading", background="#22332b", foreground="#e8f1ec",
                              font=(FONTE, 9, "bold"), relief="flat")
        self.estilo.map("success.Treeview.Heading", background=[("active", "#2a4a3b")])
        self.janela.title("BIOGLOW · Registro de Treino - FLL Challenge")
        self.janela.geometry("1280x820")
        self.janela.minsize(980, 640)
        try:
            self.janela.iconbitmap(os.path.join(pasta_base(), "icon.ico"))
        except Exception:
            pass

        self.start_var = tk.IntVar(value=1)
        self.total_points_var = tk.StringVar(value="0")

        self._montar_cabecalho()
        self._montar_barra_status()
        self._montar_corpo()
        self._atalhos()

        self.start_var.trace_add("write", self._load_start)
        self._load_start()

    # ------------------------------------------------------------------ layout
    def _montar_cabecalho(self):
        topo = tb.Frame(self.janela, bootstyle="dark", padding=(18, 12))
        topo.pack(fill="x")

        titulo = tb.Frame(topo, bootstyle="dark")
        titulo.pack(side="left")
        tb.Label(titulo, text="BIOGLOW", font=(FONTE, 18, "bold"),
                 bootstyle="inverse-dark").pack(anchor="w")
        tb.Label(titulo, text="Registro de treino · FLL Challenge 2026-27", font=(FONTE, 9),
                 bootstyle="inverse-dark").pack(anchor="w")

        self.btn_excel = tb.Button(topo, text="Salvar Excel", bootstyle="success",
                                   command=self._salvar_excel_handler)
        self.btn_graficos = tb.Button(topo, text="Gerar gráficos", bootstyle="info",
                                      command=self._gerar_graficos_handler)
        self.btn_pasta = tb.Button(topo, text="Abrir pasta", bootstyle="secondary",
                                   command=self._abrir_pasta)
        self.btn_excel.pack(side="right", padx=(8, 0))
        self.btn_graficos.pack(side="right", padx=(8, 0))
        self.btn_pasta.pack(side="right", padx=(8, 0))

    def _montar_barra_status(self):
        barra = tb.Frame(self.janela, bootstyle="dark", padding=(14, 6))
        barra.pack(side="bottom", fill="x")
        self.lbl_status = tb.Label(barra, text="Pronto.  Ctrl+S salva o Excel · Ctrl+G gera os gráficos · "
                                               "Ctrl+←/→ troca de start",
                                   bootstyle="inverse-dark", font=(FONTE, 9))
        self.lbl_status.pack(side="left")
        self.progresso = tb.Progressbar(barra, mode="indeterminate", length=140, bootstyle="success")

    def _montar_corpo(self):
        corpo = tb.Frame(self.janela)
        corpo.pack(fill="both", expand=True)

        # ---- lateral: lista de starts ----
        lateral = tb.Frame(corpo, padding=(14, 14, 10, 14), width=250)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)

        tb.Label(lateral, text="STARTS", font=(FONTE, 10, "bold"), bootstyle="success").pack(anchor="w")
        self.lbl_resumo = tb.Label(lateral, text="Nenhum start registrado", font=(FONTE, 9),
                                   justify="left")
        self.lbl_resumo.pack(anchor="w", pady=(2, 8))

        btn_limpar = tb.Button(lateral, text="Limpar este start", bootstyle="warning-outline",
                               command=self._limpar_start)
        btn_limpar.pack(side="bottom", fill="x", pady=(10, 0))

        quadro = tb.Frame(lateral)
        quadro.pack(fill="both", expand=True)
        self.lista = tb.Treeview(quadro, columns=("start", "pts"), show="headings",
                                 selectmode="browse", bootstyle="success",
                                 height=min(self.max_starts, 20))
        self.lista.heading("start", text="Start", anchor="w")
        self.lista.heading("pts", text="Pontos", anchor="e")
        self.lista.column("start", width=90, anchor="w")
        self.lista.column("pts", width=110, anchor="e")
        rolagem = tb.Scrollbar(quadro, orient="vertical", command=self.lista.yview, bootstyle="round")
        self.lista.configure(yscrollcommand=rolagem.set)
        self.lista.pack(side="left", fill="both", expand=True)
        rolagem.pack(side="right", fill="y")
        for n in range(1, self.max_starts + 1):
            self.lista.insert("", "end", iid=str(n), values=(f"Start {n}", "—"))
            self._cache_lista[n] = "—"
        self.lista.bind("<<TreeviewSelect>>", self._ao_selecionar_lista)

        tb.Separator(corpo, orient="vertical").pack(side="left", fill="y")

        # ---- principal: placar + cards ----
        principal = tb.Frame(corpo)
        principal.pack(side="left", fill="both", expand=True)

        placar = tb.Frame(principal, padding=(22, 14, 22, 4))
        placar.pack(fill="x")

        nav = tb.Frame(placar)
        nav.pack(side="left")
        tb.Button(nav, text="◀", width=3, bootstyle="secondary-outline",
                  command=lambda: self._mover(-1)).pack(side="left")
        self.lbl_start = tb.Label(nav, text="START 1", font=(FONTE, 22, "bold"),
                                  width=9, anchor="center")
        self.lbl_start.pack(side="left", padx=6)
        tb.Button(nav, text="▶", width=3, bootstyle="secondary-outline",
                  command=lambda: self._mover(1)).pack(side="left")

        nota = tb.Frame(placar)
        nota.pack(side="right")
        tb.Label(nota, text=f"/ {PONTOS_MAXIMOS} pts", font=(FONTE, 12)).pack(side="right", anchor="s", pady=(0, 8), padx=(6, 0))
        tb.Label(nota, textvariable=self.total_points_var, font=(FONTE, 38, "bold"),
                 bootstyle="success").pack(side="right")

        faixa = tb.Frame(principal, padding=(22, 0, 22, 10))
        faixa.pack(fill="x")
        self.lbl_percentual = tb.Label(faixa, text="0%", font=(FONTE, 10, "bold"), width=5, anchor="e")
        self.lbl_percentual.pack(side="right", padx=(8, 0))
        self.barra = tb.Progressbar(faixa, maximum=PONTOS_MAXIMOS, value=0, bootstyle="success")
        self.barra.pack(side="left", fill="x", expand=True)

        tb.Separator(principal).pack(fill="x")

        # ---- área rolável com os cards ----
        area = tb.Frame(principal)
        area.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(area, highlightthickness=0, bd=0, bg=self.estilo.colors.bg,
                                yscrollincrement=24)
        sb = tb.Scrollbar(area, orient="vertical", command=self.canvas.yview, bootstyle="success-round")
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scrollable_frame = tb.Frame(self.canvas, padding=(14, 10))
        self._janela_canvas = self.canvas.create_window(0, 0, window=self.scrollable_frame, anchor="nw")
        self.scrollable_frame.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._ao_redimensionar)

        self._build_mission_blocks()

    def _atalhos(self):
        j = self.janela
        j.bind("<Control-s>", lambda e: self._salvar_excel_handler())
        j.bind("<Control-g>", lambda e: self._gerar_graficos_handler())
        j.bind("<Control-Left>", lambda e: self._mover(-1))
        j.bind("<Control-Right>", lambda e: self._mover(1))
        j.bind_all("<MouseWheel>", self._rolar)
        j.bind_all("<Button-4>", self._rolar)
        j.bind_all("<Button-5>", self._rolar)

    # ------------------------------------------------------------- rolagem/grade
    def _sobre_a_area_dos_cards(self, evento):
        w = self.janela.winfo_containing(evento.x_root, evento.y_root)
        while w is not None:
            if w is self.canvas:
                return True
            w = w.master
        return False

    def _rolar(self, evento):
        if not self._sobre_a_area_dos_cards(evento):
            return
        if evento.num == 4:
            passo = -3
        elif evento.num == 5:
            passo = 3
        else:
            passo = -3 if evento.delta > 0 else 3
        self.canvas.yview_scroll(passo, "units")

    def _ao_redimensionar(self, evento):
        self.canvas.itemconfigure(self._janela_canvas, width=evento.width)
        self._reorganizar(evento.width)

    def _reorganizar(self, largura):
        """1, 2 ou 3 colunas de cards conforme a largura da janela."""
        colunas = max(1, min(3, largura // 470))
        if colunas == self._colunas:
            return
        self._colunas = colunas
        for c in range(4):
            self.scrollable_frame.columnconfigure(c, weight=0, uniform="")
        for c in range(colunas):
            self.scrollable_frame.columnconfigure(c, weight=1, uniform="card")
        for i, bloco in enumerate(self.mission_blocks.values()):
            bloco["borda"].grid(row=i // colunas, column=i % colunas, sticky="nsew", padx=7, pady=7)

    @staticmethod
    def _ajustar_quebra(label):
        """Faz o texto quebrar de acordo com a largura que o label realmente recebeu."""
        def ajustar(e):
            largura = max(80, e.width - 4)
            if abs(int(label.cget("wraplength") or 0) - largura) > 2:
                label.configure(wraplength=largura)
        label.bind("<Configure>", ajustar)

    # --------------------------------------------------------------------- cards
    def _build_mission_blocks(self):
        for nome, itens in MISSOES.items():
            self.mission_blocks[nome] = self._criar_card(nome, itens)
        self._reorganizar(max(self.canvas.winfo_width(), 940))

    def _criar_card(self, nome, itens):
        radio = eh_radio(nome)
        maximo = pontos_max_missao(nome)

        borda = tb.Frame(self.scrollable_frame, bootstyle="secondary", padding=1)
        card = tb.Frame(borda, padding=(14, 10))
        card.pack(fill="both", expand=True)

        cab = tb.Frame(card)
        cab.pack(fill="x")
        badge = tb.Label(cab, text=f"0/{maximo}", font=(FONTE, 10, "bold"),
                         bootstyle="inverse-secondary", padding=(8, 2))
        badge.pack(side="right", anchor="n")

        bloco = {"radio": radio, "var": None, "widgets": [], "borda": borda,
                 "badge": badge, "maximo": maximo, "estado": None}

        if radio:
            tb.Button(cab, text="limpar", bootstyle="link", padding=(4, 0),
                      command=lambda b=bloco: b["var"].set(-1)).pack(side="right", anchor="n", padx=4)
        titulo = tb.Label(cab, text=nome, font=(FONTE, 11, "bold"), wraplength=320, justify="left")
        titulo.pack(side="left", fill="x", expand=True, anchor="w")
        self._ajustar_quebra(titulo)

        corpo = tb.Frame(card)
        corpo.pack(fill="x", pady=(8, 0))

        if radio:
            var = tk.IntVar(value=-1)
            bloco["var"] = var
            for idx, item in enumerate(itens):
                linha = tb.Frame(corpo)
                linha.pack(fill="x", pady=3)
                tb.Label(linha, text=f"{item['pontos']}", width=3, anchor="e",
                         font=(FONTE, 10, "bold")).pack(side="right")
                tb.Radiobutton(linha, text=item["nome"], variable=var, value=idx,
                               bootstyle="success").pack(side="left", anchor="w")
                bloco["widgets"].append({"pontos": item["pontos"], "codigo": item.get("codigo")})
            var.trace_add("write", partial(self._ao_mudar_radio, nome))
        else:
            indice = {it.get("codigo"): i for i, it in enumerate(itens)}
            for idx, item in enumerate(itens):
                bonus = item["nome"].lower().startswith("bônus")
                linha = tb.Frame(corpo)
                linha.pack(fill="x", pady=3, padx=((18, 0) if bonus else 0))

                var_c = tk.IntVar(value=0)
                var_e = tk.IntVar(value=0)

                tb.Checkbutton(linha, text="erro", variable=var_e, width=5,
                               bootstyle="danger-outline-toolbutton").pack(side="right", padx=(6, 0))
                tb.Label(linha, text=f"{item['pontos']}", width=3, anchor="e",
                         font=(FONTE, 10, "bold")).pack(side="right")
                toggle = tb.Checkbutton(linha, variable=var_c, bootstyle="success-round-toggle")
                toggle.pack(side="left")
                texto = tb.Label(linha, text=item["nome"], wraplength=270, justify="left",
                                 cursor="hand2", bootstyle="info" if bonus else "default")
                texto.pack(side="left", fill="x", expand=True, padx=(2, 0))
                self._ajustar_quebra(texto)
                texto.bind("<Button-1>", lambda e, t=toggle: t.invoke())

                bloco["widgets"].append({
                    "conclui": var_c, "errou": var_e,
                    "pontos": item["pontos"], "codigo": item.get("codigo"),
                    "requer_idx": indice.get(item.get("requer")),
                })
                var_c.trace_add("write", partial(self._ao_mudar_item, nome, idx, "conclui"))
                var_e.trace_add("write", partial(self._ao_mudar_item, nome, idx, "errou"))

        return bloco

    # -------------------------------------------------------------------- dados
    def _start_atual(self):
        try:
            n = int(self.start_var.get())
        except (tk.TclError, ValueError):
            return None
        return n if 1 <= n <= self.max_starts else None

    def _get_start_storage(self, start):
        if start not in self.starts_data:
            self.starts_data[start] = {
                nome: [{"conclui": 0, "errou": 0, "pontos": w["pontos"], "codigo": w.get("codigo")}
                       for w in bloco["widgets"]]
                for nome, bloco in self.mission_blocks.items()
            }
        return self.starts_data[start]

    @staticmethod
    def _pontos_missao(radio, itens):
        if radio:
            return sum(int(i["pontos"]) for i in itens if i.get("conclui"))
        return sum(int(i["pontos"]) for i in itens if i.get("conclui") and not i.get("errou"))

    # ------------------------------------------------------------ eventos dos itens
    def _ao_mudar_radio(self, missao, *_):
        if self._carregando:
            return
        start = self._start_atual()
        if start is None:
            return
        bloco = self.mission_blocks[missao]
        itens = self._get_start_storage(start)[missao]
        sel = bloco["var"].get()
        for i, it in enumerate(itens):
            it["conclui"] = 1 if i == sel else 0
            it["errou"] = 0
        self._tocados.add(start)
        self._depois_de_alterar(missao)

    def _ao_mudar_item(self, missao, idx, quem, *_):
        if self._carregando:
            return
        start = self._start_atual()
        if start is None:
            return
        itens = self._get_start_storage(start)[missao]
        ws = self.mission_blocks[missao]["widgets"]
        w = ws[idx]

        self._carregando = True       # os .set() abaixo não disparam novas gravações
        try:
            if quem == "conclui" and w["conclui"].get():
                w["errou"].set(0)                          # concluir cancela erro
                base = w["requer_idx"]
                if base is not None:                       # bônus liga o item-base sozinho
                    ws[base]["conclui"].set(1)
                    ws[base]["errou"].set(0)
            elif quem == "errou" and w["errou"].get():
                w["conclui"].set(0)                        # errar cancela conclusão
            if not w["conclui"].get():                     # sem o base, o bônus não vale
                for outro in ws:
                    if outro["requer_idx"] == idx:
                        outro["conclui"].set(0)
            for i, wi in enumerate(ws):
                itens[i]["conclui"] = int(wi["conclui"].get())
                itens[i]["errou"] = int(wi["errou"].get())
        finally:
            self._carregando = False

        self._tocados.add(start)
        self._depois_de_alterar(missao)

    def _depois_de_alterar(self, missao):
        start = self._start_atual()
        self._atualizar_card(missao, self._get_start_storage(start)[missao])
        self._update_summary()

    # ---------------------------------------------------------------- visual
    def _atualizar_card(self, missao, itens):
        bloco = self.mission_blocks[missao]
        ganhos = self._pontos_missao(bloco["radio"], itens)
        if ganhos >= bloco["maximo"]:
            estado = "success"
        elif any(i.get("errou") for i in itens):
            estado = "danger"
        elif ganhos > 0:
            estado = "warning"
        else:
            estado = "secondary"
        chave = (ganhos, estado)
        if chave == bloco["estado"]:
            return
        bloco["estado"] = chave
        bloco["badge"].configure(text=f"{ganhos}/{bloco['maximo']}", bootstyle=f"inverse-{estado}")
        bloco["borda"].configure(bootstyle=estado)

    def _load_start(self, *_):
        start = self._start_atual()
        if start is None:
            return
        storage = self._get_start_storage(start)

        self._carregando = True
        try:
            for missao, bloco in self.mission_blocks.items():
                itens = storage[missao]
                if bloco["radio"]:
                    sel = next((i for i, it in enumerate(itens) if it.get("conclui")), -1)
                    bloco["var"].set(sel)
                else:
                    for w, it in zip(bloco["widgets"], itens):
                        w["conclui"].set(it.get("conclui", 0))
                        w["errou"].set(it.get("errou", 0))
        finally:
            self._carregando = False

        self.lbl_start.configure(text=f"START {start}")
        for missao, bloco in self.mission_blocks.items():
            self._atualizar_card(missao, storage[missao])

        self._sel_guard = True
        self.lista.selection_set(str(start))
        self.lista.see(str(start))
        self._sel_guard = False

        self.canvas.yview_moveto(0)
        self._update_summary()

    def _update_summary(self):
        start = self._start_atual()
        if start is None:
            return
        storage = self._get_start_storage(start)
        total = sum(self._pontos_missao(self.mission_blocks[m]["radio"], itens)
                    for m, itens in storage.items())

        self.total_points_var.set(str(total))
        self.barra.configure(value=total)
        self.lbl_percentual.configure(text=f"{round(100 * total / PONTOS_MAXIMOS)}%")

        if start in self._tocados:
            self._totais[start] = total
        self._atualizar_lista()

    def _atualizar_lista(self):
        melhor = max(self._totais, key=self._totais.get) if self._totais else None
        for n in range(1, self.max_starts + 1):
            if n in self._totais:
                texto = f"{self._totais[n]}" + ("  ★" if n == melhor and len(self._totais) > 1 else "")
            else:
                texto = "—"
            if self._cache_lista.get(n) != texto:
                self._cache_lista[n] = texto
                self.lista.item(str(n), values=(f"Start {n}", texto))

        if self._totais:
            valores = list(self._totais.values())
            self.lbl_resumo.configure(
                text=f"{len(valores)} start(s) registrado(s)\n"
                     f"Melhor: {max(valores)} pts (start {melhor})\n"
                     f"Média: {sum(valores) / len(valores):.0f} pts")
        else:
            self.lbl_resumo.configure(text="Nenhum start registrado")

    # ------------------------------------------------------------------ navegação
    def _ao_selecionar_lista(self, _evento):
        if self._sel_guard:
            return
        sel = self.lista.selection()
        if sel and int(sel[0]) != self.start_var.get():
            self.start_var.set(int(sel[0]))

    def _mover(self, passo):
        atual = self._start_atual() or 1
        novo = min(self.max_starts, max(1, atual + passo))
        if novo != atual:
            self.start_var.set(novo)

    def _limpar_start(self):
        start = self._start_atual()
        if start is None:
            return
        resposta = Messagebox.show_question(
            f"Apagar todas as marcações do Start {start}?", "Limpar start",
            buttons=["Cancelar:secondary", "Limpar:danger"], parent=self.janela)
        if resposta != "Limpar":
            return
        self.starts_data.pop(start, None)
        self._tocados.discard(start)
        self._totais.pop(start, None)
        self._load_start()
        self._status(f"Start {start} limpo.", "warning")

    # ----------------------------------------------------------------- exportação
    def coletar_dados_para_exportacao(self):
        rows = []
        for start, storage in sorted(self.starts_data.items()):
            if start not in self._tocados:      # starts só visitados não entram nos gráficos
                continue
            for mname, items in storage.items():
                # ----- escolha única (fichas de precisão, raízes...) -----
                if eh_radio(mname):
                    pmax = pontos_max_missao(mname)
                    sel = next((it for it in items if int(it.get("conclui", 0)) == 1), None)
                    rows.append({
                        "start": start,
                        "missao": mname,
                        "codigo": sel.get("codigo") if sel else None,
                        "item": mname,
                        "concluiu": 1 if sel else 0,
                        "errou": 0,
                        "pontos": int(sel["pontos"]) if sel else 0,
                        "pontos_max": pmax,
                    })
                    continue

                # ----- missões normais -----
                for it in items:
                    earned = int(it["pontos"]) if (it.get("conclui") and not it.get("errou")) else 0
                    rows.append({
                        "start": start,
                        "missao": mname,
                        "codigo": it.get("codigo"),
                        "item": it.get("codigo") or mname,
                        "concluiu": int(it.get("conclui", 0)),
                        "errou": int(it.get("errou", 0)),
                        "pontos": earned,
                        "pontos_max": int(it["pontos"]),
                    })
        return rows

    def _salvar_excel_handler(self):
        linhas = self.coletar_dados_para_exportacao()
        if not linhas:
            self._status("Nada para salvar ainda: marque algumas missões primeiro.", "warning")
            return

        def concluir(resultado, erro):
            ok, msg = (False, erro) if erro else resultado
            if ok:
                self._status(msg, "success")
            else:
                self._status("Não foi possível salvar o Excel.", "danger")
                Messagebox.show_error(msg, "Erro ao salvar", parent=self.janela)

        self._executar("Salvando Excel…", salvar_excel, _Snapshot(linhas), concluir)

    def _gerar_graficos_handler(self):
        linhas = self.coletar_dados_para_exportacao()
        if not linhas:
            self._status("Nada para plotar ainda: marque algumas missões primeiro.", "warning")
            return

        def concluir(resultado, erro):
            if erro:
                self._status("Erro ao gerar os gráficos.", "danger")
                Messagebox.show_error(erro, "Erro ao gerar gráficos", parent=self.janela)
            else:
                self._status(f"{len(resultado)} gráficos salvos em {os.path.dirname(resultado[0])}", "success")

        self._executar("Gerando gráficos…", gerar_graficos, _Snapshot(linhas), concluir)

    def _executar(self, texto, funcao, snapshot, concluir):
        """Roda a exportação em segundo plano para a janela não travar."""
        if self._ocupado:
            self._status("Aguarde, ainda estou processando…", "warning")
            return
        self._ocupado = True
        for b in (self.btn_excel, self.btn_graficos):
            b.configure(state="disabled")
        self.progresso.pack(side="right")
        self.progresso.start(12)
        self._status(texto, "info", ms=0)

        fila = queue.Queue()

        def trabalho():
            try:
                fila.put((funcao(snapshot), None))
            except Exception as e:      # noqa: BLE001 - mostramos a mensagem ao usuário
                fila.put((None, str(e)))

        threading.Thread(target=trabalho, daemon=True).start()

        def checar():
            try:
                resultado, erro = fila.get_nowait()
            except queue.Empty:
                self.janela.after(80, checar)
                return
            self.progresso.stop()
            self.progresso.pack_forget()
            for b in (self.btn_excel, self.btn_graficos):
                b.configure(state="normal")
            self._ocupado = False
            concluir(resultado, erro)

        self.janela.after(80, checar)

    def _abrir_pasta(self):
        pasta = pasta_saida()
        try:
            if sys.platform.startswith("win"):
                os.startfile(pasta)                         # noqa: S606
            elif sys.platform == "darwin":
                subprocess.Popen(["open", pasta])
            else:
                subprocess.Popen(["xdg-open", pasta])
        except Exception as e:                              # noqa: BLE001
            self._status(f"Não consegui abrir a pasta: {e}", "danger")

    # ---------------------------------------------------------------- status bar
    def _status(self, texto, estilo="secondary", ms=7000):
        if self._job_status:
            self.janela.after_cancel(self._job_status)
            self._job_status = None
        self.lbl_status.configure(text=texto, bootstyle=f"inverse-{estilo}" if estilo != "secondary" else "inverse-dark")
        if ms:
            self._job_status = self.janela.after(ms, lambda: self.lbl_status.configure(
                text="Pronto.", bootstyle="inverse-dark"))

    def iniciar(self):
        self.janela.mainloop()


if __name__ == "__main__":
    TabelaPontuacao(max_starts=20).iniciar()