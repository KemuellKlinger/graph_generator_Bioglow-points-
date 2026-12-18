# funcoes_excel.py
import os
import pandas as pd
from datetime import datetime

def salvar_excel(app, arquivo=None):
    try:
        dados = app.coletar_dados_para_exportacao()
        if not dados:
            return False, "Nenhum dado registrado. Adicione alguns starts antes de salvar."

        df = pd.DataFrame(dados)
        df = df.sort_values(["start", "missao", "codigo"]).reset_index(drop=True)

        resumo = df.groupby("missao").agg(
            pontos_obtidos=pd.NamedAgg(column="pontos", aggfunc="sum"),
            pontos_possiveis=pd.NamedAgg(column="pontos_max", aggfunc="sum"),
            concluidos=pd.NamedAgg(column="concluiu", aggfunc="sum"),
            erros=pd.NamedAgg(column="errou", aggfunc="sum"),
            attempts=pd.NamedAgg(column="start", aggfunc="count")
        ).reset_index()

        # --- criar pasta por data ---
        if not arquivo:
            ts = datetime.now().strftime("%d%m%Y_%H%M%S")

            data_atual = datetime.now().strftime("%d-%m-%Y")
            pasta_dia = os.path.join("assets", "graficos", data_atual)
            os.makedirs(pasta_dia, exist_ok=True)

            arquivo = os.path.join(pasta_dia, f"treino_export_{ts}.xlsx")
        else:
            os.makedirs(os.path.dirname(arquivo), exist_ok=True)

        with pd.ExcelWriter(arquivo, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="raw", index=False)
            resumo.to_excel(writer, sheet_name="resumo", index=False)

        return True, f"Arquivo salvo: {arquivo}"

    except Exception as e:
        return False, str(e)
