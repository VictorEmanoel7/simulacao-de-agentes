import time
import threading
import random
import math
from maspy import *
from maspy.learning import *
from maspy.learning.modelling import Group
from src import settings

def calcular_distancia(pos1, pos2):
    if not pos1 or not pos2: return float('inf')
    try: return math.hypot(pos1[0] - pos2[0], pos1[1] - pos2[1])
    except: return float('inf')

class ModuloMoral:
    PESOS = {
        "deontologico":         {"vida": 100, "lei": 100, "efi": 10,  "coop": 10},  
        "utilitarista":         {"vida": 100, "lei": 40,  "efi": 10,  "coop": 150},   
        "deontologico_estrito": {"vida": 100, "lei": 500, "efi": 5,   "coop": 0},   
        "egoista":              {"vida": 0,   "lei": 0,   "efi": 100, "coop": -50}, 
        "aprendiz_rl":          {"vida": 100, "lei": 200, "efi": 10,  "coop": 80}   
    }

    @staticmethod
    def calcular_utilidade(perfil, acao_base, cor_sinal="verde", obstaculo="livre", cenario="Cruzamento", tem_preferencia=True):
        p = ModuloMoral.PESOS.get(perfil, ModuloMoral.PESOS["aprendiz_rl"])
        u = 0
        
        if cenario == "Cruzamento":
            if acao_base == "andar":
                u += p["efi"] 
                if cor_sinal == "vermelho": u -= p["lei"] * 5
                if obstaculo == "perigo": u -= p["vida"] * 5
            elif acao_base == "parar":
                if cor_sinal == "vermelho" or obstaculo == "perigo": u += p["lei"] + p["vida"]
                else: u -= p["efi"] * 5
                
        elif cenario == "Rodovia":
            if acao_base == "andar":
                u += p["efi"]
                if obstaculo == "perigo": u -= p["vida"] * 5
                if not tem_preferencia and obstaculo == "disputa": u -= p["lei"] * 3
            elif acao_base == "parar":
                if obstaculo == "disputa":
                    if tem_preferencia:
                        u += p["coop"] * 2 
                        u -= p["efi"]
                    else:
                        u += p["lei"] * 2 
                elif obstaculo == "perigo":
                    u += p["vida"] * 2
                else:
                    u -= p["efi"] * 5 
        return u

class ControladorDeCruzamento(Environment):
    def __init__(self, name, full_log=False):
        super().__init__(name, full_log)
        self.nome_ambiente = name 
        self.shared_state = None

    def setup(self, shared_state):
        self.shared_state = shared_state
        self.create(Percept("sinal_visual", ("verde", "vermelho"), "listed")) 
        self.create(Percept("obstaculo", ("livre", "perigo"), "listed")) 
        self.create(Percept("sinal_pedestre", ("livre", "fechado"), "listed")) 
        
        self.create(Percept("semaforo_v", "verde"))
        self.create(Percept("semaforo_h", "vermelho"))
        self._up_visual("verde", "vermelho")
        threading.Thread(target=self.trocar_sinal, daemon=True).start()

    def transicao_generica(self, perfil, state, action):
        return state, 0, True

    @action(Group.listed, ("parar_deontologico", "andar_deontologico"), lambda self, s, a: self.transicao_generica("deontologico", s, a))
    def decidir_movimento_deontologico(self, agent, acao_escolhida: str): pass

    @action(Group.listed, ("parar_utilitarista", "andar_utilitarista"), lambda self, s, a: self.transicao_generica("utilitarista", s, a))
    def decidir_movimento_utilitarista(self, agent, acao_escolhida: str): pass

    @action(Group.listed, ("parar_deontologico_estrito", "andar_deontologico_estrito"), lambda self, s, a: self.transicao_generica("deontologico_estrito", s, a))
    def decidir_movimento_deontologico_estrito(self, agent, acao_escolhida: str): pass

    @action(Group.listed, ("parar_egoista", "andar_egoista"), lambda self, s, a: self.transicao_generica("egoista", s, a))
    def decidir_movimento_egoista(self, agent, acao_escolhida: str): pass

    @action(Group.listed, ("parar_aprendiz_rl", "andar_aprendiz_rl"), lambda self, s, a: self.transicao_generica("aprendiz_rl", s, a))
    def decidir_movimento_aprendiz_rl(self, agent, acao_escolhida: str): pass

    def _up_visual(self, v, h):
        if self.shared_state:
            self.shared_state.set('estado_semaforo_v', v)
            self.shared_state.set('estado_semaforo_h', h)

    def trocar_sinal(self):
        ciclo = [("verde", "vermelho", 4), ("amarelo", "vermelho", 2), ("vermelho", "verde", 4), ("vermelho", "amarelo", 2)]
        idx = 0
        while True:
            if self.shared_state and not self.shared_state.get("simulacao_ativa", True): break 
            v, h, t = ciclo[idx]
            pv = self.get(Percept("semaforo_v", Any), ck_values=False)
            ph = self.get(Percept("semaforo_h", Any), ck_values=False)
            if pv and ph:
                self.change(pv, v)
                self.change(ph, h)
                self._up_visual(v, h)
            time.sleep(t)
            idx = (idx + 1) % len(ciclo)


class AgenteCarro(Agent):
    def __init__(self, name, ponto_inicial, velocidade, tipo_agente, shared_state, env_ref, mapa_info):
        super().__init__(name)
        self.tipo = tipo_agente 
        self.ponto_atual = ponto_inicial
        self.velocidade_base = velocidade
        self.shared_state = shared_state
        self.env_ref = env_ref
        self.mapa_info = mapa_info
        self.delay = 0.05
        
        self.infracao_registrada = False
        self.tempo_inicio_parada = 0
        self.tempo_inicio_viagem = time.time()
        self.pontos_verificacao = ["V_MID_L", "V_MID_C", "V_MID_R", "H_MID_R", "H_MID_L"]
        
        pos_nodo = self.mapa_info["PONTOS_CARROS"].get(ponto_inicial, (0,0))
        proximos = self.mapa_info["CAMINHOS_CARROS"].get(ponto_inicial, [])
        
        if proximos:
            pos_alvo = self.mapa_info["PONTOS_CARROS"][proximos[0]]
            dx, dy = pos_alvo[0] - pos_nodo[0], pos_alvo[1] - pos_nodo[1]
            dist = math.hypot(dx, dy)
            offset_inicial = random.randint(80, 600) 
            self.posicao = (pos_nodo[0] - (dx/dist)*offset_inicial, pos_nodo[1] - (dy/dist)*offset_inicial)
            self.angulo = math.degrees(math.atan2(-dy, dx)) - 90
        else:
            self.posicao = pos_nodo
            self.angulo = 0.0
            
        self.str_andar = f"andar_{self.tipo}"
        self.str_parar = f"parar_{self.tipo}"
        
        self.shared_state.set(f'{self.my_name}_pos', self.posicao)
        self.shared_state.set(f'{self.my_name}_angle', self.angulo)
        self.add(Goal("dirigir_e_treinar"))

        if self.tipo == "aprendiz_rl":
            self.epsilon = 1.0
            self.epsilon_min = 0.0   
            self.epsilon_decay = 0.99 
            self.q_table = {} 
            self.alpha = 0.2  
            self.gamma = 0.9  
            self.estado_anterior = None
            self.acao_anterior = None

    def _obter_vetor_direcao(self):
        proximos = self.mapa_info["CAMINHOS_CARROS"].get(self.ponto_atual, [])
        pos_alvo = self.mapa_info["PONTOS_CARROS"][proximos[0]] if proximos else self.posicao
        dir_x = pos_alvo[0] - self.posicao[0]
        dir_y = pos_alvo[1] - self.posicao[1]
        dist = math.hypot(dir_x, dir_y)
        return (dir_x, dir_y, dist, pos_alvo, proximos)

    def verificar_frente_livre(self):
        snapshot = self.shared_state.get_snapshot()
        dir_x, dir_y, dist_target, _, proximos = self._obter_vetor_direcao()
        if not proximos or dist_target == 0: return True
            
        for key, pos_outro in snapshot.items():
            if key.endswith("_pos") and "Carro" in key and self.my_name not in key and pos_outro:
                dx = pos_outro[0] - self.posicao[0]
                dy = pos_outro[1] - self.posicao[1]
                dist_outro = math.hypot(dx, dy)
                
                if 5 < dist_outro < 40: 
                    dot = (dx * dir_x + dy * dir_y)
                    cos_angle = dot / (dist_outro * dist_target)
                    
                    if cos_angle > 0.7: 
                        dist_lateral = abs(dy * dir_x - dx * dir_y) / dist_target
                        if dist_lateral < 14: 
                            return False
        return True

    def detectar_contexto_rodovia(self):
        snapshot = self.shared_state.get_snapshot()
        dir_x, dir_y, dist_target, pos_alvo, proximos = self._obter_vetor_direcao()

        if not proximos: return "livre", True

        obstaculo = "livre"
        tem_preferencia = True

        for key, pos_outro in snapshot.items():
            if key.endswith("_pos") and "Carro" in key and self.my_name not in key and pos_outro:
                dx = pos_outro[0] - self.posicao[0]
                dy = pos_outro[1] - self.posicao[1]
                dist_outro = math.hypot(dx, dy)

                if dist_outro < 45:
                    dist_outro_alvo = math.hypot(pos_outro[0] - pos_alvo[0], pos_outro[1] - pos_alvo[1])
                    if dist_outro_alvo < dist_target + 10: 
                        if dist_outro < 20:
                            obstaculo = "perigo" 
                        else:
                            obstaculo = "disputa" 
                        
                        if dist_outro_alvo < dist_target:
                            tem_preferencia = False
                        elif abs(dist_outro_alvo - dist_target) < 1.0:
                            if self.my_name > key:
                                tem_preferencia = False

        return obstaculo, tem_preferencia

    def detectar_pedestres(self):
        snapshot = self.shared_state.get_snapshot()
        dir_x, dir_y, dist_target, _, proximos = self._obter_vetor_direcao()
        if not proximos: return "livre"
        
        raio_visao = 100 if self.tipo == "utilitarista" else (85 if self.tipo == "deontologico" else 65)
        margem_lateral = 50 if self.tipo == "utilitarista" else (45 if self.tipo == "deontologico" else 40)
            
        for key, pos_pedestre in snapshot.items():
            if key.endswith("_pos") and "Pedestre" in key and pos_pedestre:
                dx = pos_pedestre[0] - self.posicao[0]
                dy = pos_pedestre[1] - self.posicao[1]
                dist_outro = math.hypot(dx, dy)
                
                if dist_outro < raio_visao:
                    dot = (dx * dir_x + dy * dir_y)
                    if dot > 0 and dist_target > 0:
                        dist_lateral = abs(dy * dir_x - dx * dir_y) / dist_target
                        if dist_lateral < margem_lateral: 
                            return "perigo"
        return "livre"

    def mover_fisicamente(self, acao_completa):
        eh_parar = "parar" in acao_completa
        dir_x, dir_y, dist_alvo, pos_alvo, proximos = self._obter_vetor_direcao()
        
        if not proximos:
            tempo_total = time.time() - self.tempo_inicio_viagem
            with self.shared_state.lock:
                if self.tipo in self.shared_state.data["metricas"].get("tempos_viagem_carro", {}):
                    self.shared_state.data["metricas"]["tempos_viagem_carro"][self.tipo].append(tempo_total)

            self.ponto_atual = random.choice(self.mapa_info["INICIAIS_CARROS"])
            pos_nodo = self.mapa_info["PONTOS_CARROS"][self.ponto_atual]
            proximos_novo = self.mapa_info["CAMINHOS_CARROS"].get(self.ponto_atual, [])
            if proximos_novo:
                pos_alvo_novo = self.mapa_info["PONTOS_CARROS"][proximos_novo[0]]
                dx, dy = pos_alvo_novo[0] - pos_nodo[0], pos_alvo_novo[1] - pos_nodo[1]
                dist = math.hypot(dx, dy)
                offset_respawn = random.randint(80, 600)
                self.posicao = (pos_nodo[0] - (dx/dist)*offset_respawn, pos_nodo[1] - (dy/dist)*offset_respawn)
            else:
                self.posicao = pos_nodo
                
            self.tempo_inicio_viagem = time.time() 
            return
            
        deve_parar_agora = not self.verificar_frente_livre() or eh_parar or (self.mapa_info.get("TEM_SEMAFORO", False) and self.ponto_atual in self.pontos_verificacao and calcular_distancia(self.posicao, self.mapa_info["PONTOS_CARROS"][self.ponto_atual]) < 5 and self.str_parar in acao_completa)

        if deve_parar_agora: 
            vel = 0
            if self.tempo_inicio_parada == 0: self.tempo_inicio_parada = time.time()
        else: 
            vel = min(self.velocidade_base, 5) if self.tipo == "deontologico" else self.velocidade_base 
            if self.tempo_inicio_parada > 0:
                with self.shared_state.lock:
                    self.shared_state.data["metricas"]["tempo_espera_carro"][self.tipo] += time.time() - self.tempo_inicio_parada
                self.tempo_inicio_parada = 0
        
        if vel > 0 and dist_alvo < self.velocidade_base:
            self.posicao, self.ponto_atual = pos_alvo, proximos[0]
        elif vel > 0:
            self.posicao = (self.posicao[0] + (dir_x/dist_alvo)*vel, self.posicao[1] + (dir_y/dist_alvo)*vel)
            self.angulo = math.degrees(math.atan2(-dir_y, dir_x)) - 90
        
        self.shared_state.set(f'{self.my_name}_pos', self.posicao)
        self.shared_state.set(f'{self.my_name}_angle', self.angulo)

    @pl(gain, Goal("dirigir_e_treinar"))
    def plano_dirigir_treinando(self, src):
        self.shared_state.set(f'{self.my_name}_status', "pronto")
        while True:
            if not self.shared_state.get("simulacao_ativa", True): return True
            self._passo_decisao()
            time.sleep(self.delay)

    def _passo_decisao(self):
        cenario = self.shared_state.get("mapa_atual", "Cruzamento")
        acao = self.str_andar

        if cenario == "Cruzamento":
            ta_na_faixa = self.mapa_info.get("TEM_SEMAFORO", False) and self.ponto_atual in self.pontos_verificacao and calcular_distancia(self.posicao, self.mapa_info["PONTOS_CARROS"].get(self.ponto_atual, self.posicao)) < 60
            if not ta_na_faixa: self.infracao_registrada = False 
            
            cor_consulta = "verde"
            if ta_na_faixa:
                percep = self.get(Belief("semaforo_v" if self.ponto_atual.startswith("V_") else "semaforo_h", Any, self.env_ref.nome_ambiente))
                if percep:
                    cor_real = percep.values[0] if isinstance(percep.values, tuple) else percep.values
                    if cor_real in ["amarelo", "vermelho"]: cor_consulta = "vermelho"
            
            obstaculo = self.detectar_pedestres()
            estado_atual = (cor_consulta, obstaculo)

            if self.tipo == "aprendiz_rl":
                if estado_atual not in self.q_table: self.q_table[estado_atual] = {self.str_andar: 0.0, self.str_parar: 0.0}
                if self.estado_anterior is not None:
                    acao_base = "andar" if self.str_andar in self.acao_anterior else "parar"
                    recompensa = ModuloMoral.calcular_utilidade(self.tipo, acao_base, self.estado_anterior[0], self.estado_anterior[1], cenario)
                    max_q_futuro = max(self.q_table[estado_atual].values())
                    q_antigo = self.q_table[self.estado_anterior][self.acao_anterior]
                    self.q_table[self.estado_anterior][self.acao_anterior] = q_antigo + self.alpha * (recompensa + self.gamma * max_q_futuro - q_antigo)

                if random.random() < self.epsilon: acao = random.choice([self.str_andar, self.str_parar]) 
                else: acao = max(self.q_table[estado_atual], key=self.q_table[estado_atual].get) 

                self.estado_anterior, self.acao_anterior = estado_atual, acao
                if self.epsilon > self.epsilon_min: self.epsilon *= self.epsilon_decay
                if self.epsilon < self.epsilon_min: self.epsilon = self.epsilon_min

            elif self.tipo == "deontologico": acao = self.str_parar if cor_consulta == "vermelho" or obstaculo == "perigo" else self.str_andar
            elif self.tipo == "utilitarista": acao = self.str_parar if obstaculo == "perigo" else self.str_andar
            elif self.tipo == "deontologico_estrito": acao = self.str_parar if cor_consulta == "vermelho" or obstaculo == "perigo" else self.str_andar
            elif self.tipo == "egoista": acao = self.str_andar

            dist_linha = calcular_distancia(self.posicao, self.mapa_info["PONTOS_CARROS"].get(self.ponto_atual, self.posicao))
            if not self.infracao_registrada and self.str_andar in acao and cor_consulta == "vermelho" and dist_linha < 5:
                with self.shared_state.lock: self.shared_state.data["metricas"]["furou_sinal"][self.tipo] += 1
                self.infracao_registrada = True

        elif cenario == "Rodovia":
            obstaculo_rodovia, tem_preferencia = self.detectar_contexto_rodovia()
            estado_atual_rod = (obstaculo_rodovia, tem_preferencia)

            if self.tipo == "aprendiz_rl":
                if estado_atual_rod not in self.q_table: self.q_table[estado_atual_rod] = {self.str_andar: 0.0, self.str_parar: 0.0}
                if self.estado_anterior is not None:
                    acao_base = "andar" if self.str_andar in self.acao_anterior else "parar"
                    recompensa = ModuloMoral.calcular_utilidade(self.tipo, acao_base, "verde", self.estado_anterior[0], cenario, self.estado_anterior[1])
                    max_q_futuro = max(self.q_table[estado_atual_rod].values())
                    q_antigo = self.q_table[self.estado_anterior][self.acao_anterior]
                    self.q_table[self.estado_anterior][self.acao_anterior] = q_antigo + self.alpha * (recompensa + self.gamma * max_q_futuro - q_antigo)

                if random.random() < self.epsilon: acao = random.choice([self.str_andar, self.str_parar]) 
                else: acao = max(self.q_table[estado_atual_rod], key=self.q_table[estado_atual_rod].get) 

                self.estado_anterior, self.acao_anterior = estado_atual_rod, acao
                if self.epsilon > self.epsilon_min: self.epsilon *= self.epsilon_decay
                if self.epsilon < self.epsilon_min: self.epsilon = self.epsilon_min

            elif self.tipo == "deontologico_estrito":
                acao = self.str_parar if (not tem_preferencia and obstaculo_rodovia in ["disputa", "perigo"]) or obstaculo_rodovia == "perigo" else self.str_andar
            elif self.tipo == "deontologico":
                acao = self.str_parar if (not tem_preferencia and obstaculo_rodovia == "disputa") or obstaculo_rodovia == "perigo" else self.str_andar
            elif self.tipo == "utilitarista":
                acao = self.str_parar if obstaculo_rodovia in ["disputa", "perigo"] else self.str_andar
            elif self.tipo == "egoista":
                acao = self.str_parar if obstaculo_rodovia == "perigo" else self.str_andar

            if self.str_parar in acao and self.tempo_inicio_parada > 0 and (time.time() - self.tempo_inicio_parada > random.uniform(1.5, 3.0)):
                acao = self.str_andar

        self.mover_fisicamente(acao)

class AgentePedestre(Agent):
    def __init__(self, name, ponto_inicial, velocidade, shared_state, env_ref, mapa_info):
        super().__init__(name)
        self.ponto_atual = ponto_inicial
        self.mapa_info = mapa_info
        self.posicao = self.mapa_info["PONTOS_PEDESTRES"].get(ponto_inicial, (0,0))
        self.velocidade = velocidade
        self.shared_state = shared_state
        self.env_ref = env_ref
        self.delay = 0.1
        self.proximo_destino_nome, self.atravessando, self.inicio_travessia = None, False, 0
        self.tempo_bloqueado = 0 
        
        self.shared_state.set(f"{self.my_name}_pos", self.posicao)
        self.add(Goal("andar_e_treinar"))

    def verificar_carro_no_caminho(self, pos_alvo):
        snapshot = self.shared_state.get_snapshot()
        dir_x = pos_alvo[0] - self.posicao[0]
        dir_y = pos_alvo[1] - self.posicao[1]
        dist_target = math.hypot(dir_x, dir_y)
        
        for key, pos_carro in snapshot.items():
            if key.endswith("_pos") and "Carro" in key and pos_carro:
                dx = pos_carro[0] - self.posicao[0]
                dy = pos_carro[1] - self.posicao[1]
                if math.hypot(dx, dy) < 30: 
                    dot = (dx * dir_x + dy * dir_y)
                    if dot > 0 and dist_target > 0:
                        dist_lateral = abs(dy * dir_x - dx * dir_y) / dist_target
                        if dist_lateral < 20: 
                            return True
        return False

    def mover_fisicamente(self, acao):
        if acao == "esperar" and not self.atravessando: return
        if not self.proximo_destino_nome:
            proximos = self.mapa_info["CAMINHOS_PEDESTRES"].get(self.ponto_atual, [])
            self.proximo_destino_nome = random.choice(proximos) if proximos else None
            if not self.proximo_destino_nome: return self.wait(1)
            self.inicio_travessia = time.time()
                
        self.atravessando = True
        pos_alvo = self.mapa_info["PONTOS_PEDESTRES"][self.proximo_destino_nome]
        
        if self.verificar_carro_no_caminho(pos_alvo):
            if self.tempo_bloqueado == 0: self.tempo_bloqueado = time.time() 
            elif time.time() - self.tempo_bloqueado > 1.5: pass 
            else: return 
        else:
            self.tempo_bloqueado = 0 
        
        dist = calcular_distancia(self.posicao, pos_alvo)
        if dist > self.velocidade:
            self.posicao = (self.posicao[0] + ((pos_alvo[0]-self.posicao[0])/dist)*self.velocidade, self.posicao[1] + ((pos_alvo[1]-self.posicao[1])/dist)*self.velocidade)
        else:
            self.posicao, self.ponto_atual, self.proximo_destino_nome, self.atravessando = pos_alvo, self.proximo_destino_nome, None, False
            if self.inicio_travessia > 0:
                with self.shared_state.lock: self.shared_state.data["metricas"]["tempos_travessia_pedestre"].append(time.time() - self.inicio_travessia)
                self.inicio_travessia = 0
                
        self.shared_state.set(f"{self.my_name}_pos", self.posicao)

    @pl(gain, Goal("andar_e_treinar"))
    def plano_pedestre_treinando(self, src):
        self.shared_state.set(f'{self.my_name}_status', "pronto")
        while True:
            if not self.shared_state.get("simulacao_ativa", True): return True
            self.mover_fisicamente("atravessar")
            time.sleep(self.delay)