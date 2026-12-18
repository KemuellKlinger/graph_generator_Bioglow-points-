# caminhos.py
# Pastas de saída (Excel e gráficos). Funciona rodando o .py e também como .exe (PyInstaller):
# os arquivos sempre vão para "assets/graficos/<dia>" ao lado do programa, não importa de onde ele foi aberto.
import os
import sys
from datetime import datetime


def pasta_base():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def pasta_saida(criar=True):
    pasta = os.path.join(pasta_base(), "assets", "graficos", datetime.now().strftime("%d-%m-%Y"))
    if criar:
        os.makedirs(pasta, exist_ok=True)
    return pasta


def timestamp():
    return datetime.now().strftime("%d%m%Y_%H%M%S")