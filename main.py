# main.py
from interface import TabelaPontuacao

def main():
    app = TabelaPontuacao(max_starts=20)
    app.iniciar()

if __name__ == "__main__":
    main()
