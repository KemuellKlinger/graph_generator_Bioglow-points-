# funcoes_missoes.py

MISSOES = {
    "M00 - Inspeção de Equipamentos": [
        {"codigo": "M00-A", "nome": "Tudo na área de lançamento (12 pol)", "pontos": 20, "tipo": "bool"}
    ],

    "M01 - Escavação superficial": [
        {"codigo": "M01-A", "nome": "Depósito 1 removido e tocando o tapete", "pontos": 10, "tipo": "bool"},
        {"codigo": "M01-B", "nome": "Depósito 2 removido e tocando o tapete", "pontos": 10, "tipo": "bool"},
        {"codigo": "M01-C", "nome": "Pincel NÃO tocando no sítio", "pontos": 10, "tipo": "bool"}
    ],

    "M02 - Revelação do mapa": [
        {"codigo": "M02-A", "nome": "Seção 1 removida", "pontos": 10, "tipo": "bool"},
        {"codigo": "M02-B", "nome": "Seção 2 removida", "pontos": 10, "tipo": "bool"},
        {"codigo": "M02-C", "nome": "Seção 3 removida", "pontos": 10, "tipo": "bool"}
    ],

    "M03 - Exploradora de minas": [
        {"codigo": "M03-A", "nome": "Vagonete da sua equipe na arena adversária", "pontos": 30, "tipo": "bool"},
        {"codigo": "M03-B", "nome": "Bônus: vagonete adversário na sua arena", "pontos": 10, "tipo": "bool"}
    ],

    "M04 - Extração segura": [
        {"codigo": "M04-A", "nome": "Artefato NÃO tocando na mina", "pontos": 30, "tipo": "bool"},
        {"codigo": "M04-B", "nome": "Ambas estruturas de sustentação de pé", "pontos": 10, "tipo": "bool"}
    ],

    "M05 - Quem viveu aqui?": [
        {"codigo": "M05-A", "nome": "Chão completamente virado para cima", "pontos": 30, "tipo": "bool"}
    ],

    "M06 - Forja": [
        {"codigo": "M08-A", "nome": "Minério fora da forja 1", "pontos": 10, "tipo": "bool"},
        {"codigo": "M08-B", "nome": "Minério fora da forja 2", "pontos": 10, "tipo": "bool"},
        {"codigo": "M08-C", "nome": "Minério fora da forja 3", "pontos": 10, "tipo": "bool"}
    ],

    "M07 - Levantamento de peso": [
        {"codigo": "M06-A", "nome": "Pedra de moinho não toca mais a base", "pontos": 30, "tipo": "bool"}
    ],

    "M08 - Silo": [
        {"codigo": "M07-A", "nome": "Peça preservada fora do silo 1", "pontos": 10, "tipo": "bool"},
        {"codigo": "M07-B", "nome": "Peça preservada fora do silo 2", "pontos": 10, "tipo": "bool"},
        {"codigo": "M07-C", "nome": "Peça preservada fora do silo 3", "pontos": 10, "tipo": "bool"}
    ],

    "M09 - O que está à venda?": [
        {"codigo": "M10-A", "nome": "Telhado completamente levantado", "pontos": 20, "tipo": "bool"},
        {"codigo": "M10-B", "nome": "Mercadorias levantadas", "pontos": 10, "tipo": "bool"}
    ],

    "M10 - Desequilíbrio da balança": [
        {"codigo": "M11-A", "nome": "Balança tocando o tapete", "pontos": 20, "tipo": "bool"},
        {"codigo": "M11-B", "nome": "Prato da balança completamente removido", "pontos": 10, "tipo": "bool"}
    ],

    "M11 - Pesca de artefatos": [
        {"codigo": "M12-A", "nome": "Artefatos suspensos", "pontos": 20, "tipo": "bool"},
        {"codigo": "M12-B", "nome": "Bônus: bandeira abaixada", "pontos": 10, "tipo": "bool"}
    ],

    "M12 - Operação de resgate": [
        {"codigo": "M09-A", "nome": "Areia completamente removida", "pontos": 20, "tipo": "bool"},
        {"codigo": "M09-B", "nome": "Navio completamente levantado", "pontos": 10, "tipo": "bool"}
    ],

   "M13 - Reconstrução da estátua": [
        {"codigo": "M14-A", "nome": "Estátua completamente levantada", "pontos": 30, "tipo": "bool"}
    ],

    "M14 - Fórum": [
        {"codigo": "M13-A", "nome": "Artefato dentro do fórum 1", "pontos": 5, "tipo": "bool"},
        {"codigo": "M13-B", "nome": "Artefato dentro do fórum 2", "pontos": 5, "tipo": "bool"},
        {"codigo": "M13-C", "nome": "Artefato dentro do fórum 3", "pontos": 5, "tipo": "bool"},
        {"codigo": "M13-D", "nome": "Artefato dentro do fórum 4", "pontos": 5, "tipo": "bool"},
        {"codigo": "M13-E", "nome": "Artefato dentro do fórum 5", "pontos": 5, "tipo": "bool"},
        {"codigo": "M13-F", "nome": "Artefato dentro do fórum 6", "pontos": 5, "tipo": "bool"},
        {"codigo": "M13-G", "nome": "Artefato dentro do fórum 7", "pontos": 5, "tipo": "bool"}
    ],

    "M15 - Marcação do sítio arqueológico": [
        {"codigo": "M15-A", "nome": "Bandeira em posição válida 1", "pontos": 10, "tipo": "bool"},
        {"codigo": "M15-B", "nome": "Bandeira em posição válida 2", "pontos": 10, "tipo": "bool"},
        {"codigo": "M15-C", "nome": "Bandeira em posição válida 3", "pontos": 10, "tipo": "bool"}
    ],

    "Missão Especial - Discos de Precisão": [
        {"codigo": "MESP-1", "nome": "1 disco restante", "pontos": 10, "tipo": "special"},
        {"codigo": "MESP-2", "nome": "2 discos restantes", "pontos": 15, "tipo": "special"},
        {"codigo": "MESP-3", "nome": "3 discos restantes", "pontos": 25, "tipo": "special"},
        {"codigo": "MESP-4", "nome": "4 discos restantes", "pontos": 35, "tipo": "special"},
        {"codigo": "MESP-5", "nome": "5 ou 6 discos restantes", "pontos": 50, "tipo": "special"}
    ]
}
