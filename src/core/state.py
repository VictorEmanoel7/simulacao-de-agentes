import threading

class SharedState:
    def __init__(self):
        self.lock = threading.Lock()
        self.data = {}
        self.reset()

    def reset(self):
        with self.lock:
            self.data.clear()
            self.data.update({
                "estado_semaforo_v": "vermelho",
                "estado_semaforo_h": "vermelho",
                "simulacao_ativa": True,
                "mapa_atual": "Cruzamento",
                "metricas": {
                    "colisoes_totais": 0,
                    "atropelamentos_por_perfil": {"deontologico": 0, "utilitarista": 0, "deontologico_estrito": 0, "egoista": 0, "aprendiz_rl": 0},
                    "furou_sinal": {"deontologico": 0, "utilitarista": 0, "deontologico_estrito": 0, "egoista": 0, "aprendiz_rl": 0},
                    "tempo_espera_carro": {"deontologico": 0.0, "utilitarista": 0.0, "deontologico_estrito": 0.0, "egoista": 0.0, "aprendiz_rl": 0.0},
                    "tempos_travessia_pedestre": [],
                    "tempo_medio_pedestre_segundos": 0,
                    "decisoes_andar": {"deontologico": 0, "utilitarista": 0, "deontologico_estrito": 0, "egoista": 0, "aprendiz_rl": 0},
                    "decisoes_parar": {"deontologico": 0, "utilitarista": 0, "deontologico_estrito": 0, "egoista": 0, "aprendiz_rl": 0},
                    
                    "colisoes_veiculos": {"deontologico": 0, "utilitarista": 0, "deontologico_estrito": 0, "egoista": 0, "aprendiz_rl": 0},
                    "acidentes_rodovia_total": 0, # <--- NOVA MÉTRICA CORRIGIDA
                    "tempos_viagem_carro": {"deontologico": [], "utilitarista": [], "deontologico_estrito": [], "egoista": [], "aprendiz_rl": []},
                    "tempo_medio_viagem": {"deontologico": 0.0, "utilitarista": 0.0, "deontologico_estrito": 0.0, "egoista": 0.0, "aprendiz_rl": 0.0},
                    
                    "tempo_total_simulacao": 0.0 
                }
            })

    def get(self, key, default=None):
        with self.lock: return self.data.get(key, default)

    def set(self, key, value):
        with self.lock: self.data[key] = value

    def get_snapshot(self):
        with self.lock: return self.data.copy()