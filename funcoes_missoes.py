# funcoes_missoes.py
# FIRST LEGO League Challenge - temporada BIOGLOW (2026-2027)
# Fonte: Robot Game Rulebook + Scoresheet oficial. Confira sempre os "Challenge Updates",
# eles podem mudar regras e pontos durante a temporada.
#
# Formato:
#   "tipo": "bool"    -> caixa de marcar (concluiu) + "Errou (zera)"
#   "requer": "COD"   -> (opcional) bônus que só vale se o item COD estiver marcado;
#                        a interface marca o item-base sozinha e desmarca o bônus se o base sair
#   "tipo": "special" -> grupo de opções onde só UMA pode ser escolhida (radio)
#                        (a interface detecta isso sozinha pelo "tipo" do primeiro item)

MISSOES = {
    "M00 - Inspeção de Equipamento": [
        {"codigo": "M00-A", "nome": "Tudo cabe em UMA área de lançamento (máx. 305 mm)", "pontos": 20, "tipo": "bool"},
    ],

    "M01 - Drone Survey (Levantamento com drone)": [
        {"codigo": "M01-A", "nome": "Drone não toca mais o tapete", "pontos": 20, "tipo": "bool"},
        {"codigo": "M01-B", "nome": "Bônus: mapa LiDAR virado e marcador na área de levantamento", "pontos": 10, "tipo": "bool", "requer": "M01-A"},
    ],

    "M02 - Exploding Seeds (Sementes explosivas)": [
        {"codigo": "M02-A", "nome": "Semente 1 fora da haste", "pontos": 10, "tipo": "bool"},
        {"codigo": "M02-B", "nome": "Semente 2 fora da haste", "pontos": 10, "tipo": "bool"},
        {"codigo": "M02-C", "nome": "Semente 3 fora da haste", "pontos": 10, "tipo": "bool"},
    ],

    "M03 - Flip the Rock (Vire a pedra)": [
        {"codigo": "M03-A", "nome": "Bandeira de pesquisa abaixada", "pontos": 20, "tipo": "bool"},
        {"codigo": "M03-B", "nome": "Bônus: pedra de volta na posição inicial", "pontos": 10, "tipo": "bool", "requer": "M03-A"},
    ],

    "M04 - Lucky Leaves (Folhas da sorte)": [
        # Atenção: se o katydid terminar FORA do habitat (mesmo em parte), a missão zera.
        # Nesse caso marque "Errou (zera)" nos dois itens.
        {"codigo": "M04-A", "nome": "1 folha removida (não toca o ninho)", "pontos": 10, "tipo": "bool"},
        {"codigo": "M04-B", "nome": "Bônus: 2ª folha removida e katydid na posição original", "pontos": 20, "tipo": "bool", "requer": "M04-A"},
    ],

    "M05 - Reaching Roots (Raízes)": [
        {"codigo": "M05-A", "nome": "Raiz parcialmente estendida", "pontos": 10, "tipo": "special"},
        {"codigo": "M05-B", "nome": "Raiz completamente estendida", "pontos": 20, "tipo": "special"},
    ],

    "M06 - Leafcutter Frenzy (Formigas cortadeiras)": [
        # A formiga precisa estar tocando o ninho para os fragmentos valerem.
        {"codigo": "M06-A", "nome": "Fragmento de folha 1 dentro do ninho", "pontos": 10, "tipo": "bool"},
        {"codigo": "M06-B", "nome": "Fragmento de folha 2 dentro do ninho", "pontos": 10, "tipo": "bool"},
        {"codigo": "M06-C", "nome": "Fragmento de folha 3 dentro do ninho", "pontos": 10, "tipo": "bool"},
        {"codigo": "M06-D", "nome": "Fragmento de folha 4 dentro do ninho", "pontos": 10, "tipo": "bool"},
    ],

    "M07 - Humongous Fungus (Fungo gigante)": [
        {"codigo": "M07-A", "nome": "Micélio completamente estendido", "pontos": 20, "tipo": "bool"},
        {"codigo": "M07-B", "nome": "Bônus: conexão 1 com a raiz do adversário", "pontos": 10, "tipo": "bool", "requer": "M07-A"},
        {"codigo": "M07-C", "nome": "Bônus: conexão 2 com a raiz do adversário", "pontos": 10, "tipo": "bool", "requer": "M07-A"},
    ],

    "M08 - Tangled (Emaranhado)": [
        {"codigo": "M08-A", "nome": "Trepadeira tocando o tapete", "pontos": 30, "tipo": "bool"},
    ],

    "M09 - Research Platform (Plataforma de pesquisa)": [
        {"codigo": "M09-A", "nome": "Plataforma de pesquisa levantada", "pontos": 10, "tipo": "bool"},
        {"codigo": "M09-B", "nome": "Câmera-armadilha instalada", "pontos": 10, "tipo": "bool"},
        {"codigo": "M09-C", "nome": "Semente não toca mais a árvore", "pontos": 10, "tipo": "bool"},
    ],

    "M10 - Fragile Microhabitats (Microhabitats frágeis)": [
        {"codigo": "M10-A", "nome": "Habitat da aranha na posição original", "pontos": 10, "tipo": "bool"},
        {"codigo": "M10-B", "nome": "Habitat do caracol na posição original", "pontos": 10, "tipo": "bool"},
    ],

    "M11 - Window to the Past (Janela para o passado)": [
        {"codigo": "M11-A", "nome": "Tampa da raiz abaixada, tocando o tapete", "pontos": 20, "tipo": "bool"},
    ],

    "M12 - Forest Elder (Ancião da floresta)": [
        {"codigo": "M12-A", "nome": "Bengala completamente levantada, tocando a árvore", "pontos": 20, "tipo": "bool"},
        {"codigo": "M12-B", "nome": "Amarra de apoio em volta do poste", "pontos": 10, "tipo": "bool"},
    ],

    "M13 - Keystone Species (Espécie-chave)": [
        {"codigo": "M13-A", "nome": "Sua espécie-chave na plataforma e árvores jovens levantadas", "pontos": 30, "tipo": "bool"},
    ],

    "M14 - Seeds of Renewal (Sementes da renovação)": [
        {"codigo": "M14-A", "nome": "Semente 1 na estação de replantio", "pontos": 5, "tipo": "bool"},
        {"codigo": "M14-B", "nome": "Bônus: semente 1 também tocando o tapete", "pontos": 5, "tipo": "bool", "requer": "M14-A"},
        {"codigo": "M14-C", "nome": "Semente 2 na estação de replantio", "pontos": 5, "tipo": "bool"},
        {"codigo": "M14-D", "nome": "Bônus: semente 2 também tocando o tapete", "pontos": 5, "tipo": "bool", "requer": "M14-C"},
        {"codigo": "M14-E", "nome": "Semente 3 na estação de replantio", "pontos": 5, "tipo": "bool"},
        {"codigo": "M14-F", "nome": "Bônus: semente 3 também tocando o tapete", "pontos": 5, "tipo": "bool", "requer": "M14-E"},
        {"codigo": "M14-G", "nome": "Semente 4 na estação de replantio", "pontos": 5, "tipo": "bool"},
        {"codigo": "M14-H", "nome": "Bônus: semente 4 também tocando o tapete", "pontos": 5, "tipo": "bool", "requer": "M14-G"},
    ],

    "M15 - Biocentric Architecture (Arquitetura biocêntrica)": [
        {"codigo": "M15-A", "nome": "Copa de nidificação levantada", "pontos": 10, "tipo": "bool"},
        {"codigo": "M15-B", "nome": "Claraboia do jardim completamente encaixada", "pontos": 10, "tipo": "bool"},
        {"codigo": "M15-C", "nome": "Escotilha do composto totalmente aberta, tocando o tapete", "pontos": 10, "tipo": "bool"},
        # Só 1 bônus é possível: mina = copa, cidade = claraboia, fazenda = escotilha
        {"codigo": "M15-D", "nome": "Bônus ambiental (maior necessidade ecológica do dock)", "pontos": 10, "tipo": "bool"},
    ],

    "Fichas de Precisão": [
        {"codigo": "FP-1", "nome": "1 ficha restante", "pontos": 10, "tipo": "special"},
        {"codigo": "FP-2", "nome": "2 fichas restantes", "pontos": 15, "tipo": "special"},
        {"codigo": "FP-3", "nome": "3 fichas restantes", "pontos": 25, "tipo": "special"},
        {"codigo": "FP-4", "nome": "4 fichas restantes", "pontos": 35, "tipo": "special"},
        {"codigo": "FP-5", "nome": "5 ou 6 fichas restantes", "pontos": 50, "tipo": "special"},
    ],
}


def eh_radio(nome_missao):
    """True se a missão é de escolha única (itens com tipo 'special')."""
    itens = MISSOES.get(nome_missao, [])
    return bool(itens) and itens[0].get("tipo") == "special"


def pontos_max_missao(nome_missao):
    """Máximo de pontos da missão (radio = maior opção; demais = soma dos itens)."""
    itens = MISSOES[nome_missao]
    if eh_radio(nome_missao):
        return max(int(i["pontos"]) for i in itens)
    return sum(int(i["pontos"]) for i in itens)


# Pontuação máxima do robot game (sem Gracious Professionalism)
PONTOS_MAXIMOS = sum(pontos_max_missao(m) for m in MISSOES)