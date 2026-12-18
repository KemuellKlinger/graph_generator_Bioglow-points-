import os
import ttkbootstrap as tb
import tkinter as tk
from ttkbootstrap.dialogs import Messagebox
from functools import partial

from funcoes_missoes import MISSOES
from funcoes_excel import salvar_excel
from funcoes_graficos import gerar_graficos

ASSETS_DIR = os.path.join("assets", "graficos")
os.makedirs(ASSETS_DIR, exist_ok=True)


class TabelaPontuacao:
    def __init__(self, max_starts=50):
        self.JANELA_LARGURA = 1050
        self.JANELA_ALTURA = 700
        self.TEMA = "superhero"
        self.FONTE_NEGRITO = ('Segoe UI', 15, 'bold')
        self.FONTE_PADRAO = ('Segoe UI', 12)
        self.max_starts = max_starts
        # flag para bloquear gravação enquanto carregamos valores nos widgets
        self._carregando = False

        self.starts_data = {}

        # janela
        self.janela = tb.Window(themename=self.TEMA)
        self.janela.title("Registro de Treino - FLLC (Unearthed)")
        self.janela.geometry(f"{self.JANELA_LARGURA}x{self.JANELA_ALTURA}")

        # top frame controls
        top = tb.Frame(self.janela, padding=8)
        top.pack(fill="x")

        tb.Label(top, text="Start:", font=self.FONTE_NEGRITO).pack(side="left")
        self.start_var = tk.IntVar(value=1)
        self.start_var.trace_add("write", lambda *args: self._load_start())
        self.spin_start = tb.Spinbox(
            top, from_=1, to=self.max_starts, width=5,
            textvariable=self.start_var
        )
        self.spin_start.pack(side="left", padx=6)

        tb.Button(top, text="Limpar Start", bootstyle="warning-outline",
                  command=self._limpar_start).pack(side="left", padx=6)

        tb.Button(top, text="Salvar em Excel", bootstyle="success-outline",
                  command=self._salvar_excel_handler).pack(side="right", padx=6)

        tb.Button(top, text="Gerar Gráficos", bootstyle="info-outline",
                  command=self._gerar_graficos_handler).pack(side="right", padx=6)

        # scroll area
        canvas = tk.Canvas(self.janela)
        scrollbar = tb.Scrollbar(self.janela, orient="vertical", command=canvas.yview)
        self.canvas = canvas

        self.scrollable_frame = tb.Frame(canvas)
        self.center_frame = tb.Frame(self.scrollable_frame)
        self.center_frame.pack(anchor="center", pady=10)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        def _on_mousewheel_linux(event):
            if event.num == 4:
                self.canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                self.canvas.yview_scroll(1, "units")

        self.janela.bind_all("<MouseWheel>", _on_mousewheel)
        self.janela.bind_all("<Button-4>", _on_mousewheel_linux)
        self.janela.bind_all("<Button-5>", _on_mousewheel_linux)

        canvas_window = canvas.create_window(
            0, 0,
            window=self.scrollable_frame,
            anchor="n"
        )

        canvas.bind("<Configure>", lambda e:
            canvas.itemconfig(canvas_window, width=e.width)
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # criar blocos por missão
        self.mission_blocks = {}
        self._build_mission_blocks()

        self.total_points_var = tk.StringVar(value="0")

        tb.Label(top, text="Pontos do Start:", font=('Segoe UI', 18, 'bold')).pack(side="left", padx=(5, 10))
        tb.Label(top, textvariable=self.total_points_var, font=('Segoe UI', 18, 'bold')).pack(side="left")

        # carrega o start inicial
        self._load_start()

    def _build_mission_blocks(self):
        for mission_name, items in MISSOES.items():
            is_especial_discos = (mission_name == "Missão Especial - Discos de Precisão")

            header = tb.Frame(self.center_frame)
            header.pack(fill="x", pady=(4, 2), padx=8)
            btn = tb.Button(header, text=mission_name, bootstyle="secondary", width=90)
            btn.pack(side="left", anchor="w")

            content = tb.Frame(self.center_frame, padding=6, relief="ridge")
            content.pack(fill="x", padx=16, pady=(0, 6))

            widgets = []

            if is_especial_discos:
                # RADIOBUTTON: apenas um selecionado
                radio_var = tk.IntVar(value=-1)
                for idx, item in enumerate(items):
                    row = tb.Frame(content)
                    row.pack(fill="x", pady=2)
                    rb = tb.Radiobutton(
                        row,
                        text=item["nome"],
                        variable=radio_var,
                        value=idx,
                        bootstyle="success"
                    )
                    rb.pack(side="left", anchor="w")

                    widgets.append({
                        "tipo": "radio",
                        "var": radio_var,
                        "idx": idx,
                        "pontos": item["pontos"],
                        "codigo": item.get("codigo")
                    })

                # trace no IntVar do grupo de radio (apenas 1 trace por grupo)
                radio_var.trace_add("write", partial(self._save_widget_state, mission_name, 0))

            else:
                # MISSÕES NORMAIS: CHECKBUTTON + ERRO
                for idx, item in enumerate(items):
                    row = tb.Frame(content)
                    row.pack(fill="x", pady=2)

                    var_conclui = tk.IntVar(value=0)
                    var_errou = tk.IntVar(value=0)

                    chk_conclui = tb.Checkbutton(row, text=item["nome"], variable=var_conclui, bootstyle="success")
                    chk_conclui.pack(side="left", anchor="w")

                    chk_errou = tb.Checkbutton(row, text="Errou (zera)", variable=var_errou, bootstyle="danger")
                    chk_errou.pack(side="left", padx=8)

                    pontos_lbl = tb.Label(row, text=f"{item['pontos']} pts", font=self.FONTE_PADRAO)
                    pontos_lbl.pack(side="right")

                    # cada IntVar tem trace para salvar quando o usuário altera
                    var_conclui.trace_add("write", partial(self._save_widget_state, mission_name, idx))
                    var_errou.trace_add("write", partial(self._save_widget_state, mission_name, idx))

                    widgets.append({
                        "tipo": "check",
                        "conclui": var_conclui,
                        "errou": var_errou,
                        "pontos": item["pontos"],
                        "codigo": item.get("codigo")
                    })

            self.mission_blocks[mission_name] = {"header": header, "content": content, "widgets": widgets}

    def _get_start_storage(self, start):
        if start not in self.starts_data:
            self.starts_data[start] = {}
            for mission_name, block in self.mission_blocks.items():
                self.starts_data[start][mission_name] = []

                if block["widgets"][0]["tipo"] == "radio":
                    for w in block["widgets"]:
                        self.starts_data[start][mission_name].append({
                            "conclui": 0,
                            "errou": 0,
                            "pontos": w["pontos"],
                            "codigo": w.get("codigo")
                        })
                else:
                    for w in block["widgets"]:
                        self.starts_data[start][mission_name].append({
                            "conclui": 0,
                            "errou": 0,
                            "pontos": w["pontos"],
                            "codigo": w.get("codigo")
                        })
        return self.starts_data[start]

    def _save_widget_state(self, mission_name, idx, *args):
        # evita gravação enquanto estamos preenchendo os widgets via _load_start()
        if getattr(self, "_carregando", False):
            return

        start = int(self.start_var.get())
        storage = self._get_start_storage(start)
        block = self.mission_blocks[mission_name]

        if block["widgets"][0]["tipo"] == "radio":
            # para radio: o grupo tem um IntVar (widgets[0]['var']) que indica o index selecionado
            selecionado = block["widgets"][0]["var"].get()
            # zera todos e marca apenas o selecionado
            for item in storage[mission_name]:
                item["conclui"] = 0
                item["errou"] = 0
            if 0 <= selecionado < len(storage[mission_name]):
                storage[mission_name][selecionado]["conclui"] = 1
        else:
            w = block["widgets"][idx]

            # evita marcar os dois simultaneamente
            if w["conclui"].get() == 1:
                # se marcou concluir desmarca erro
                w["errou"].set(0)
            if w["errou"].get() == 1:
                # se marcou erro desmarca concluir
                w["conclui"].set(0)

            storage[mission_name][idx]["conclui"] = int(w["conclui"].get())
            storage[mission_name][idx]["errou"] = int(w["errou"].get())

        # atualiza sumário (total) após salvar
        self._update_summary()

    def _load_start(self):
        start = int(self.start_var.get())

        # bloquear gravações enquanto preenchemos os widgets
        self._carregando = True

        storage = self._get_start_storage(start)

        for mission_name, block in self.mission_blocks.items():
            if block["widgets"][0]["tipo"] == "radio":
                selecionado = -1
                for idx, it in enumerate(storage[mission_name]):
                    if it.get("conclui", 0) == 1:
                        selecionado = idx
                        break
                # seta o IntVar do grupo radio (não salvará por causa do _carregando=True)
                block["widgets"][0]["var"].set(selecionado)
            else:
                for idx, w in enumerate(block["widgets"]):
                    state = storage[mission_name][idx]
                    # setando os IntVars; traces não irão gravar por causa do bloqueio
                    w["conclui"].set(state.get("conclui", 0))
                    w["errou"].set(state.get("errou", 0))

        # liberar gravações
        self._carregando = False

        # atualiza sumário com os valores carregados
        self._update_summary()

    def _update_summary(self):
        start = int(self.start_var.get())
        storage = self._get_start_storage(start)

        total = 0
        for mname, items in storage.items():
            for it in items:
                if it.get("errou"):
                    continue
                if it.get("conclui"):
                    total += int(it.get("pontos", 0))

        self.total_points_var.set(str(total))

    def _limpar_start(self):
        start = int(self.start_var.get())

        if start in self.starts_data:
            del self.starts_data[start]

        # recria storage vazio e atualiza widgets sem disparar saves
        storage = self._get_start_storage(start)

        # bloquear traces enquanto limpamos a interface
        self._carregando = True

        for mission_name, block in self.mission_blocks.items():
            if block["widgets"][0]["tipo"] == "radio":
                block["widgets"][0]["var"].set(-1)
            else:
                for w in block["widgets"]:
                    w["conclui"].set(0)
                    w["errou"].set(0)

        # liberar gravações
        self._carregando = False

        self._update_summary()
        Messagebox.show_info("Limpo", f"Start {start} limpo.")

    def coletar_dados_para_exportacao(self):
        rows = []

        for start, storage in sorted(self.starts_data.items()):
            for mname, items in storage.items():

                # ----- CASO ESPECIAL: Missão dos Discos -----
                if mname == "Missão Especial - Discos de Precisão":
                    # items = lista de opções (radios). Apenas 1 pode estar com conclui == 1.
                    selecionado = None
                    for it in items:
                        if int(it.get("conclui", 0)) == 1:
                            selecionado = it
                            break

                    if selecionado is None:
                        rows.append({
                            "start": start,
                            "missao": mname,
                            "codigo": None,
                            "item": mname,
                            "concluiu": 0,
                            "errou": 0,
                            "pontos": 0,
                            "pontos_max": 50
                        })
                    else:
                        earned = int(selecionado["pontos"]) if not int(selecionado.get("errou", 0)) else 0
                        rows.append({
                            "start": start,
                            "missao": mname,
                            "codigo": selecionado.get("codigo"),
                            "item": mname,
                            "concluiu": int(selecionado.get("conclui", 0)),
                            "errou": int(selecionado.get("errou", 0)),
                            "pontos": earned,
                            "pontos_max": 50  # potencial fixo por start para os discos
                        })

                    continue

                # ----- MISSÕES NORMAIS -----
                for it in items:
                    earned = 0
                    if not it.get("errou") and it.get("conclui"):
                        earned = int(it["pontos"])

                    pontos_max = int(it["pontos"])

                    rows.append({
                        "start": start,
                        "missao": mname,
                        "codigo": it.get("codigo"),
                        "item": it.get("codigo") or mname,
                        "concluiu": int(it.get("conclui", 0)),
                        "errou": int(it.get("errou", 0)),
                        "pontos": earned,
                        "pontos_max": pontos_max
                    })

        return rows

    def _salvar_excel_handler(self):
        ok, msg = salvar_excel(self)
        if ok:
            Messagebox.show_info("Sucesso", msg)
        else:
            Messagebox.show_error("Erro", msg)

    def _gerar_graficos_handler(self):
        try:
            out_files = gerar_graficos(self)
            Messagebox.show_info("Gráficos gerados", "Arquivos:\n" + "\n".join(out_files))
        except Exception as e:
            Messagebox.show_error("Erro ao gerar gráficos", str(e))

    def iniciar(self):
        self.janela.mainloop()


if __name__ == "__main__":
    app = TabelaPontuacao(max_starts=25)
    app.iniciar()
