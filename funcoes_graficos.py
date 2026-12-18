# funcoes_graficos.py
import os
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

ASSETS_DIR = os.path.join("assets", "graficos")
os.makedirs(ASSETS_DIR, exist_ok=True)

# pasta do dia (ex: 2025-11-17)
DATA_ATUAL = datetime.now().strftime("%d-%m-%Y")
PASTA_DIA = os.path.join(ASSETS_DIR, DATA_ATUAL)
os.makedirs(PASTA_DIA, exist_ok=True)


def gerar_graficos(app):
    dados = app.coletar_dados_para_exportacao()
    if not dados:
        raise RuntimeError("Nenhum dado disponível para gerar gráficos.")

    df = pd.DataFrame(dados)
    out_files = []

    # ===============================================================
    # 1) Pontos por start
    # ===============================================================
    pts_start = df.groupby("start").agg(
        pontos_real=pd.NamedAgg(column="pontos", aggfunc="sum"),
        pontos_max=pd.NamedAgg(column="pontos_max", aggfunc="sum")
    ).reset_index()

    plt.figure(figsize=(8, 4))
    plt.plot(pts_start["start"], pts_start["pontos_real"], marker='o', label="Real", color='seagreen')
    plt.plot(pts_start["start"], pts_start["pontos_max"], marker='x', linestyle="--",
             label="Máximo possível", color='gray')
    plt.xlabel("Start")
    plt.ylabel("Pontos")
    plt.title("Pontos por Start (real vs máximo)")
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)

    max_pts = 545
    plt.ylim(0, max_pts)
    plt.yticks(range(0, max_pts + 10, 25))

    plt.tight_layout()
    fname = os.path.join(PASTA_DIA, f"pontos_por_start_{_ts()}.png")
    plt.savefig(fname)
    plt.close()
    out_files.append(fname)

    # ===============================================================
    # 2) Taxa de acerto por missão (%)
    # ===============================================================
    taxa_list = []
    for missao, g in df.groupby("missao"):
        total_starts = g["start"].nunique()
        starts_concluidos = g.groupby("start")["concluiu"].max().sum()

        taxa_list.append({
            "missao": missao,
            "taxa_acerto_%": (starts_concluidos / total_starts) * 100
        })

    grp = pd.DataFrame(taxa_list)

    plt.figure(figsize=(10, 5))
    bars = plt.barh(grp["missao"], grp["taxa_acerto_%"], color='steelblue')
    plt.xlabel("Taxa de acerto (%)")
    plt.title("Taxa de acerto por missão")
    plt.xlim(0, 100)
    plt.xticks(range(0, 110, 10))
    plt.grid(axis='x', linestyle='--', alpha=0.5)

    for bar in bars:
        width = bar.get_width()
        plt.text(width + 1, bar.get_y() + bar.get_height() / 2,
                 f"{width:.1f}%", va='center')

    plt.tight_layout()
    fname = os.path.join(PASTA_DIA, f"taxa_acerto_por_missao_{_ts()}.png")
    plt.savefig(fname)
    plt.close()
    out_files.append(fname)

    # ===============================================================
    # 3) Erros por missão
    # ===============================================================
    grp_err = df.groupby("missao").agg(
        erros=pd.NamedAgg(column="errou", aggfunc="sum")
    ).reset_index()

    plt.figure(figsize=(10, 5))
    bars = plt.barh(grp_err["missao"], grp_err["erros"], color='indianred')
    plt.xlabel("Total de erros")
    plt.title("Erros por missão")
    plt.xticks(range(0, max(grp_err["erros"]) + 2, 1))
    plt.grid(axis='x', linestyle='--', alpha=0.5)

    for bar in bars:
        width = bar.get_width()
        plt.text(width + 0.1, bar.get_y() + bar.get_height() / 2,
                 f"{int(width)}", va='center')

    plt.tight_layout()
    fname = os.path.join(PASTA_DIA, f"erros_por_missao_{_ts()}.png")
    plt.savefig(fname)
    plt.close()
    out_files.append(fname)

    # ===============================================================
    # 4) Potencial vs Real  (CORRIGIDO)
    # ===============================================================

    potencia_list = []

    # Cada missão será analisada separadamente
    for missao, g in df.groupby("missao"):

        # SOMA REAL TOTAL (do jeito que já estava certo)
        pontos_real = g["pontos"].sum()

        # SOMA DO POTENCIAL:
        # → Para cada start, somamos TODOS os pontos possíveis daquela missão
        # → Depois somamos entre starts
        pontos_potenciais = (
            g.groupby(["start", "missao"])["pontos_max"].sum().sum()
        )

        potencia_list.append({
            "missao": missao,
            "pontos_real": pontos_real,
            "potencial": pontos_potenciais
        })

    grp_pts = pd.DataFrame(potencia_list)

    # ---------- Plotagem ----------
    x = range(len(grp_pts))
    width = 0.35
    plt.figure(figsize=(20, 6))

    bars1 = plt.bar(x, grp_pts["potencial"], width=width,
                    label="Potencial", color='lightgray')
    bars2 = plt.bar([i + width for i in x], grp_pts["pontos_real"], width=width,
                    label="Real", color='seagreen')

    plt.xticks([i + width / 2 for i in x], grp_pts["missao"],
            rotation=45, ha="right")
    plt.ylabel("Pontos")
    plt.title("Potencial (máx) vs Pontos realizados por missão")
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.5)

    y_max = max(grp_pts["potencial"].max(), grp_pts["pontos_real"].max()) * 1.15
    plt.ylim(0, y_max)
    plt.yticks(range(0, int(y_max) + 10, 25))

    for bar in bars1:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2,
                height + y_max * 0.01,
                f"{int(height)}", ha='center')

    for bar in bars2:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2,
                height + y_max * 0.01,
                f"{int(height)}", ha='center')

    plt.tight_layout()
    fname = os.path.join(PASTA_DIA, f"potencial_vs_real_{_ts()}.png")
    plt.savefig(fname)
    plt.close()
    out_files.append(fname)

    return out_files


def _ts():
    return datetime.now().strftime("%d%m%Y_%H%M%S")
