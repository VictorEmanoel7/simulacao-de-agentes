LARGURA_TELA = 720
ALTURA_TELA = 720

COR_FUNDO_UI = (245, 245, 250)
COR_TEXTO_PRIMARIO = (30, 30, 40)
COR_TEXTO_SECUNDARIO = (60, 60, 70)

COR_SEMAFORO_VERMELHO = (255, 0, 0)
COR_SEMAFORO_VERDE = (0, 255, 0)
COR_SEMAFORO_AMARELO = (255, 255, 0)
COR_SEMAFORO_DESLIGADO = (180, 180, 180)

COR_CARRO_DEONTOLOGICO = (0, 0, 255)
COR_CARRO_UTILITARISTA = (0, 255, 0)
COR_CARRO_DEONTOLOGICO_ESTRITO = (220, 220, 0)
COR_CARRO_EGOISTA = (255, 0, 0)
COR_CARRO_APRENDIZ_RL = (40, 40, 40)

LARGURA_CARRO = 25
ALTURA_CARRO = 50
RAIO_PEDESTRE = 15
COR_PEDESTRE = (50, 150, 255)
COR_COLISAO_PEDESTRE = (255, 255, 0)
COR_PEDESTRE_ESPERANDO = (150, 150, 150)

POSICAO_SEMAFORO_VERTICAL = (470, 420)
POSICAO_SEMAFORO_HORIZONTAL = (470, 280)

MAPA_1_CRUZAMENTO = {
    "PONTOS_CARROS": {
        "V_START_L": (300, 720), "V_START_C": (360, 720), "V_START_R": (420, 720),
        "V_CHANGE_L": (300, 600), "V_CHANGE_C": (360, 600), "V_CHANGE_R": (420, 600),
        "V_MID_L": (300, 490), "V_MID_C": (360, 490), "V_MID_R": (420, 490),
        "V_INT_L": (300, 387), "V_INT_C": (360, 387), "V_INT_R": (420, 387),
        "V_EVAL_C": (360, 300), "V_EVAL_R": (420, 300),
        "V_END_C": (360, 0), "V_END_R": (420, 0),
        "H_START_R": (720, 348), "H_START_L": (719, 387),
        "H_CHANGE_R": (650, 348), "H_CHANGE_L": (650, 387),
        "H_MID_R": (550, 348), "H_MID_L": (550, 387),
        "H_INT_R": (420, 348), "H_INT_L": (420, 387),
        "PX1_EVAL_H": (240, 387), "PX1_EVAL_V": (240, 387),
        "H_END_L": (0, 387),
    },
    "CAMINHOS_CARROS": {
        "V_START_L": ["V_CHANGE_L"], "V_START_C": ["V_CHANGE_C"], "V_START_R": ["V_CHANGE_R"],
        "V_CHANGE_L": ["V_MID_L", "V_CHANGE_C"], "V_CHANGE_C": ["V_MID_C", "V_CHANGE_L", "V_CHANGE_R"],
        "V_CHANGE_R": ["V_MID_R", "V_CHANGE_C"],
        "V_MID_L": ["V_INT_L"], "V_MID_C": ["V_INT_C"], "V_MID_R": ["V_INT_R"],
        "V_INT_L": ["PX1_EVAL_V"], "V_INT_C": ["V_EVAL_C"], "V_INT_R": ["V_EVAL_R"],
        "V_EVAL_C": ["V_END_C"], "V_EVAL_R": ["V_END_R"],
        "H_START_R": ["H_CHANGE_R"], "H_START_L": ["H_CHANGE_L"],
        "H_CHANGE_R": ["H_MID_R", "H_CHANGE_L"], "H_CHANGE_L": ["H_MID_L", "H_CHANGE_R"],
        "H_MID_R": ["H_INT_R"], "H_MID_L": ["H_INT_L"],
        "H_INT_R": ["V_END_R"], "H_INT_L": ["PX1_EVAL_H"],
        "PX1_EVAL_H": ["H_END_L"], "PX1_EVAL_V": ["H_END_L"],
        "V_END_C": [], "V_END_R": [], "H_END_L": [],
    },
    "PONTOS_PEDESTRES": {
        "P1": (195, 449), "P2": (520, 449), "P3": (520, 235),
        "P4": (195, 243), "P5": (5, 244),   "P6": (195, 10),
        "P7": (711, 248), "P8": (510, 10),  "P9": (195, 690),
        "P10": (5, 449),  "P11": (715, 449),"P12": (520, 689),
    },
    "CAMINHOS_PEDESTRES": {
        "P1": ["P2", "P4", "P9", "P10"],
        "P2": ["P1", "P3", "P11", "P12"],
        "P3": ["P2", "P4", "P7", "P8"],
        "P4": ["P1", "P3", "P5", "P6"],
        "P5": ["P4"],
        "P6": ["P4"],
        "P7": ["P3"],
        "P8": ["P3"],
        "P9": ["P1"],
        "P10": ["P1"],
        "P11": ["P2"],
        "P12": ["P2"],
    },
    "FUNDO": "mapa_cidade.jpg",
    "INICIAIS_CARROS": ["V_START_L", "V_START_C", "V_START_R", "H_START_R", "H_START_L"],
    "INICIAIS_PEDESTRES": ["P5", "P6", "P7", "P8", "P9", "P10", "P11", "P12"],
    "TEM_SEMAFORO": True
}

MAPA_2_RODOVIA = {
    "PONTOS_CARROS": {
        "N1": (5, 225), "N2": (3, 279), "N3": (3, 333), "N4": (4, 391),
        "N5": (16, 694), "N6": (280, 226), "N7": (170, 281), "N8": (164, 338),
        "N9": (289, 388), "N10": (214, 249), "N11": (211, 361), "N12": (475, 333),
        "N13": (318, 446), "N14": (476, 390), "N15": (714, 332), "N16": (710, 394),
    },
    "CAMINHOS_CARROS": {
        "N1": ["N6"], "N2": ["N7"], "N3": ["N8"], "N4": ["N9"],
        "N5": ["N13"], "N6": ["N12"], "N7": ["N10"], "N8": ["N11"],
        "N9": ["N14"], "N10": ["N6"], "N11": ["N9"], "N12": ["N15"],
        "N13": ["N14"], "N14": ["N16"], "N15": [], "N16": [],
    },
    "PONTOS_PEDESTRES": {},
    "CAMINHOS_PEDESTRES": {},
    "FUNDO": "rodovia.png",
    "INICIAIS_CARROS": ["N1", "N2", "N3", "N4", "N5"],
    "INICIAIS_PEDESTRES": [],
    "TEM_SEMAFORO": False
}

MAPAS = {
    "Cruzamento": MAPA_1_CRUZAMENTO,
    "Rodovia": MAPA_2_RODOVIA
}