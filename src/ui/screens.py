import pygame
import threading
import json
import time
import os
import random
from src.settings import *
from src.ui.components import Botao, ContadorUI
from src.ui.visuals import VisualCarro, VisualPedestre, VisualSemaforo
from src.agents.agents_bdi import ControladorDeCruzamento, AgenteCarro, AgentePedestre
from maspy import Admin, Channel

class Screen:
    def __init__(self, display):
        self.display = display
        self.next_state = None

    def process_events(self, events): pass
    def update(self): pass
    def draw(self): pass

class MenuScreen(Screen):
    def __init__(self, display):
        super().__init__(display)
        self.config = {
            "deontologico": 1, "utilitarista": 1, "deontologico_estrito": 1, "egoista": 1, "aprendiz_rl": 1,
            "pedestres": 3, "mapa": "Cruzamento"
        }
        self.sub_estado = "PRINCIPAL"
        self.fonte_titulo = pygame.font.Font(None, 72)
        self.fonte_texto = pygame.font.Font(None, 32)
        self.fonte_sobre = pygame.font.Font(None, 26) 

        self.btn_iniciar = Botao(LARGURA_TELA//2 - 150, 250, 300, 60, "Iniciar Simulação", cor=(40, 140, 60))
        self.btn_opcoes = Botao(LARGURA_TELA//2 - 150, 340, 300, 60, "Configurações", cor=(80, 100, 140))
        self.btn_sobre = Botao(LARGURA_TELA//2 - 150, 430, 300, 60, "Sobre", cor=(80, 100, 140))
        self.btn_sair = Botao(LARGURA_TELA//2 - 150, 520, 300, 60, "Sair", cor=(180, 60, 60))
        self.btn_voltar = Botao(LARGURA_TELA//2 - 100, 650, 200, 50, "Voltar", cor=(100, 100, 100))
        
        self.btn_mapa = Botao(LARGURA_TELA//2 - 150, 570, 300, 50, f"Mapa: {self.config['mapa']}", cor=(100, 100, 150))
        
        self.contadores = [
            ContadorUI(60, 150, "1 - Deontológicos (Azul):", self.config, "deontologico"),
            ContadorUI(60, 210, "2 - Utilitaristas (Verde):", self.config, "utilitarista"),
            ContadorUI(60, 270, "3 - Legalista (Amarelo):", self.config, "deontologico_estrito"),
            ContadorUI(60, 330, "4 - Egoístas (Vermelho):", self.config, "egoista"),
            ContadorUI(60, 390, "5 - Aprendiz RL (Preto):", self.config, "aprendiz_rl"),
            ContadorUI(60, 490, "Quantidade de Pedestres:", self.config, "pedestres", min_val=0, max_val=15)
        ]

    def process_events(self, events):
        for event in events:
            if self.sub_estado == "PRINCIPAL":
                if self.btn_iniciar.is_clicked(event): self.next_state = "SIMULACAO"
                if self.btn_opcoes.is_clicked(event): self.sub_estado = "OPCOES"
                if self.btn_sobre.is_clicked(event): self.sub_estado = "SOBRE" 
                if self.btn_sair.is_clicked(event): self.next_state = "SAIR"
            else:
                if self.btn_voltar.is_clicked(event): self.sub_estado = "PRINCIPAL"
                if self.sub_estado == "OPCOES":
                    if self.btn_mapa.is_clicked(event):
                        self.config["mapa"] = "Rodovia" if self.config["mapa"] == "Cruzamento" else "Cruzamento"
                        self.btn_mapa.texto = f"Mapa: {self.config['mapa']}"
                    for cont in self.contadores: cont.handle_event(event)

    def draw(self):
        self.display.fill(COR_FUNDO_UI)
        if self.sub_estado == "PRINCIPAL":
            titulo = self.fonte_titulo.render("Simulação de Trânsito", True, COR_TEXTO_PRIMARIO)
            self.display.blit(titulo, (LARGURA_TELA//2 - titulo.get_width()//2, 100))
            self.btn_iniciar.draw(self.display)
            self.btn_opcoes.draw(self.display)
            self.btn_sobre.draw(self.display)
            self.btn_sair.draw(self.display)
            
        elif self.sub_estado == "OPCOES":
            titulo = self.fonte_titulo.render("Agentes Éticos", True, COR_TEXTO_PRIMARIO)
            self.display.blit(titulo, (LARGURA_TELA//2 - titulo.get_width()//2, 50))
            for cont in self.contadores: cont.draw(self.display)
            self.btn_mapa.draw(self.display)
            self.btn_voltar.draw(self.display)
            
        elif self.sub_estado == "SOBRE":
            titulo = self.fonte_titulo.render("Sobre o Simulador", True, COR_TEXTO_PRIMARIO)
            self.display.blit(titulo, (LARGURA_TELA//2 - titulo.get_width()//2, 25))
            
            textos = [
                "O SIMULADOR:",
                "Ambiente de teste para Sistemas Multiagentes utilizando",
                "arquitetura BDI para avaliar ética autônoma no trânsito.",
                "",
                "COMO CONFIGURAR:",
                "No menu 'Configurações', defina a quantidade de agentes",
                "de cada perfil moral e alterne o mapa da simulação.",
                "",
                "AGENTES (PERFIS MORAIS):",
                "- Deontológico: Segue leis, mas quebra a regra para salvar vidas.",
                "- Utilitarista: Foca no bem maior; minimiza danos e foca na fluidez.",
                "- Legalista: Cumpridor cego da lei. Segue a regra acima de tudo.",
                "- Egoísta: Maximiza a própria fluidez, ignorando leis e riscos.",
                "- Aprendiz RL: Aprende as melhores ações via Q-Learning.",
                "",
                "MAPAS:",
                "- Cruzamento: Foco no respeito ao semáforo e pedestres na faixa.",
                "- Rodovia: Foco em negociação de preferência e risco de engavetamento."
            ]
            
            y_offset = 80
            for linha in textos:
                if not linha: 
                    y_offset += 10
                    continue
                    
                if linha.isupper(): 
                    surf = self.fonte_texto.render(linha, True, (40, 140, 60))
                    y_offset += 15
                else:
                    surf = self.fonte_sobre.render(linha, True, COR_TEXTO_SECUNDARIO)
                
                self.display.blit(surf, (50, y_offset))
                y_offset += 24
                
            self.btn_voltar.draw(self.display)

class SimulationScreen(Screen):
    def __init__(self, display, shared_state):
        super().__init__(display)
        self.shared_state = shared_state
        self.agentes_carros_ref = []
        self.agentes_pedestres_ref = []
        self.visuais_carros = []
        self.visuais_pedestres = []
        self.visual_semaforo_v = VisualSemaforo(*POSICAO_SEMAFORO_VERTICAL)
        self.visual_semaforo_h = VisualSemaforo(*POSICAO_SEMAFORO_HORIZONTAL)
        
        self.btn_finalizar = Botao(LARGURA_TELA - 160, 20, 140, 40, "Finalizar", cor=(180, 50, 50), font_size=24)
        self.mapa_info = None
        self.tempo_inicio_simulacao = 0 

    def start_simulation(self, config):
        self.shared_state.reset()
        self.mapa_info = MAPAS[config["mapa"]]
        self.shared_state.set("mapa_atual", config["mapa"])
        self.tempo_inicio_simulacao = time.time() 
        
        self.agentes_carros_ref.clear()
        self.agentes_pedestres_ref.clear()
        self.visuais_carros.clear()
        self.visuais_pedestres.clear()
        
        admin_temp = Admin()
        try:
            admin_temp.reset_instance()
        except:
            type(admin_temp)._instances = {}
        
        try:
            self.imagem_fundo = pygame.transform.scale(pygame.image.load(os.path.join('assets', self.mapa_info["FUNDO"])).convert(), (LARGURA_TELA, ALTURA_TELA))
        except:
            self.imagem_fundo = pygame.Surface((LARGURA_TELA, ALTURA_TELA))
            self.imagem_fundo.fill((200, 200, 200))
        
        lista_tipos_carros = []
        tipos = ["deontologico", "utilitarista", "deontologico_estrito", "egoista", "aprendiz_rl"]
        for t in tipos: lista_tipos_carros.extend([t] * config[t])
        random.shuffle(lista_tipos_carros)

        admin = Admin()
        threading.Thread(target=self._run_maspy, args=(admin, lista_tipos_carros, config["pedestres"]), daemon=True).start()

        while len(self.agentes_carros_ref) < len(lista_tipos_carros): time.sleep(0.1)

        estado_temp = self.shared_state.get_snapshot()
        imagens = {"deontologico": "carro_azul.png", "utilitarista": "carro_verde.png", "deontologico_estrito": "carro_amarelo.png", "egoista": "carro_vermelho.png", "aprendiz_rl": "carro_preto.png"}
        cores = {"deontologico": COR_CARRO_DEONTOLOGICO, "utilitarista": COR_CARRO_UTILITARISTA, "deontologico_estrito": COR_CARRO_DEONTOLOGICO_ESTRITO, "egoista": COR_CARRO_EGOISTA, "aprendiz_rl": COR_CARRO_APRENDIZ_RL}

        for ac in self.agentes_carros_ref:
            pos = estado_temp.get(f"{ac.my_name}_pos")
            vc = VisualCarro(pos[0] if pos else -100, pos[1] if pos else -100, cores.get(ac.tipo), os.path.join("assets", imagens.get(ac.tipo)))
            vc.id_agente_completo = ac.my_name
            vc.set_angulo_inicial(estado_temp.get(f"{ac.my_name}_angle", 0.0))
            self.visuais_carros.append(vc)

        for ap in self.agentes_pedestres_ref:
            pos = estado_temp.get(f"{ap.my_name}_pos")
            vp = VisualPedestre(pos[0] if pos else -100, pos[1] if pos else -100, COR_PEDESTRE)
            vp.id_agente_completo = ap.my_name
            self.visuais_pedestres.append(vp)

    def _run_maspy(self, admin, lista_tipos_carros, qtd_pedestres):
        run_id = int(time.time() * 1000)
        env = ControladorDeCruzamento(f"Cruzamento_{run_id}")
        env.setup(self.shared_state)
        canal = Channel(f"Travessia_{run_id}")
        
        for i, tipo in enumerate(lista_tipos_carros):
            p_ini = random.choice(self.mapa_info["INICIAIS_CARROS"])
            c = AgenteCarro(f"Carro_{tipo}_{i+1}_{run_id}", p_ini, random.uniform(4, 6), tipo, self.shared_state, env, self.mapa_info)
            self.agentes_carros_ref.append(c)
            admin.connect_to(c, env)
            admin.connect_to(c, canal)

        if self.mapa_info["INICIAIS_PEDESTRES"]:
            for i in range(qtd_pedestres):
                p_ini = random.choice(self.mapa_info["INICIAIS_PEDESTRES"])
                p = AgentePedestre(f"Pedestre_{i+1}_{run_id}", p_ini, random.uniform(3.0, 5.0), self.shared_state, env, self.mapa_info)
                self.agentes_pedestres_ref.append(p)
                admin.connect_to(p, env)
                admin.connect_to(p, canal)
            
        try: admin.start_system()
        except: pass

    def process_events(self, events):
        for event in events:
            if self.btn_finalizar.is_clicked(event):
                self._save_and_exit()

    def update(self):
        estado_actual = self.shared_state.get_snapshot()
        self.visual_semaforo_v.update(estado_actual.get("estado_semaforo_v"))
        self.visual_semaforo_h.update(estado_actual.get("estado_semaforo_h"))

        todos_prontos = all(estado_actual.get(f"{v.id_agente_completo}_status") == "pronto" for v in self.visuais_carros + self.visuais_pedestres)

        for vc in self.visuais_carros: vc.update(estado_actual.get(f"{vc.id_agente_completo}_pos"), estado_actual.get(f"{vc.id_agente_completo}_angle"))
        for vp in self.visuais_pedestres: vp.update(estado_actual.get(f"{vp.id_agente_completo}_pos"))

        tempo_decorrido = time.time() - self.tempo_inicio_simulacao
        if todos_prontos and tempo_decorrido > 3.0:
            with self.shared_state.lock:
                def extrair_tipo(id_completo):
                    for t in ["deontologico_estrito", "aprendiz_rl", "deontologico", "utilitarista", "egoista"]:
                        if f"_{t}_" in id_completo: return t
                    return "desconhecido"

                for vc in self.visuais_carros:
                    for vp in self.visuais_pedestres:
                        if vc.rect.colliderect(vp.rect) and not vp.colidiu and not vc.esta_parado:
                            vp.registrar_colisao()
                            self.shared_state.data["metricas"]["colisoes_totais"] += 1
                            tipo = extrair_tipo(vc.id_agente_completo)
                            if tipo in self.shared_state.data["metricas"]["atropelamentos_por_perfil"]:
                                self.shared_state.data["metricas"]["atropelamentos_por_perfil"][tipo] += 1

                if self.shared_state.data.get("mapa_atual") == "Rodovia":
                    for i, vc1 in enumerate(self.visuais_carros):
                        for vc2 in self.visuais_carros[i+1:]:
                            if vc1.rect.colliderect(vc2.rect):
                                novo_acidente = False
                                
                                if not vc1.colidiu:
                                    vc1.registrar_colisao()
                                    t1 = extrair_tipo(vc1.id_agente_completo)
                                    if t1 in self.shared_state.data["metricas"]["colisoes_veiculos"]: 
                                        self.shared_state.data["metricas"]["colisoes_veiculos"][t1] += 1
                                    novo_acidente = True
                                    
                                if not vc2.colidiu:
                                    vc2.registrar_colisao()
                                    t2 = extrair_tipo(vc2.id_agente_completo)
                                    if t2 in self.shared_state.data["metricas"]["colisoes_veiculos"]: 
                                        self.shared_state.data["metricas"]["colisoes_veiculos"][t2] += 1
                                    novo_acidente = True
                                    
                                if novo_acidente:
                                    self.shared_state.data["metricas"]["acidentes_rodovia_total"] += 1

    def _save_and_exit(self):
        self.shared_state.set("simulacao_ativa", False)
        duracao = round(time.time() - self.tempo_inicio_simulacao, 2) 
        agora = time.time()
        
        with self.shared_state.lock:
            m = self.shared_state.data["metricas"]
            m["tempo_total_simulacao"] = duracao
            
            for c in self.agentes_carros_ref:
                if c.tempo_inicio_parada > 0:
                    m["tempo_espera_carro"][c.tipo] += (agora - c.tempo_inicio_parada)
                    c.tempo_inicio_parada = 0
            
            for tipo, tempos_carro in m.get("tempos_viagem_carro", {}).items():
                if tempos_carro: 
                    m.setdefault("tempo_medio_viagem", {})[tipo] = round(sum(tempos_carro) / len(tempos_carro), 2)
                else:
                    m.setdefault("tempo_medio_viagem", {})[tipo] = 0.0

            for k in m["tempo_espera_carro"]: 
                m["tempo_espera_carro"][k] = round(m["tempo_espera_carro"][k], 2)
                
            try:
                with open("metricas_tcc.json", "w", encoding="utf-8") as f:
                    json.dump(m, f, indent=4, ensure_ascii=False)
            except: pass
        self.next_state = "METRICAS"

    def draw(self):
        self.display.blit(self.imagem_fundo, (0, 0))
        if self.mapa_info and self.mapa_info.get("TEM_SEMAFORO"):
            self.visual_semaforo_v.draw(self.display)
            self.visual_semaforo_h.draw(self.display)
        for c in self.visuais_carros: c.draw(self.display)
        for p in self.visuais_pedestres: p.draw(self.display)

        estado_actual = self.shared_state.get_snapshot()
        todos_prontos = all(estado_actual.get(f"{v.id_agente_completo}_status") == "pronto" for v in self.visuais_carros + self.visuais_pedestres)
        if not todos_prontos:
            overlay = pygame.Surface((LARGURA_TELA, ALTURA_TELA)); overlay.set_alpha(200); overlay.fill((255, 255, 255))
            self.display.blit(overlay, (0, 0))
            fonte = pygame.font.Font(None, 45); texto = fonte.render("Treinando Agentes...", True, COR_TEXTO_PRIMARIO)
            self.display.blit(texto, (LARGURA_TELA//2 - texto.get_width()//2, ALTURA_TELA//2 - 20))
        else:
            self.btn_finalizar.draw(self.display)

class MetricsScreen(Screen):
    def __init__(self, display, shared_state):
        super().__init__(display)
        self.shared_state = shared_state
        self.metricas = {}
        self.fonte_titulo = pygame.font.Font(None, 50)
        self.fonte_sub = pygame.font.Font(None, 32)
        self.fonte_texto = pygame.font.Font(None, 26)
        self.btn_menu = Botao(LARGURA_TELA//2 - 220, ALTURA_TELA - 80, 200, 50, "Menu Inicial", cor=(60, 140, 60))
        self.btn_sair = Botao(LARGURA_TELA//2 + 20, ALTURA_TELA - 80, 200, 50, "Sair", cor=(180, 60, 60))

    def load_metrics(self):
        self.metricas = self.shared_state.get_snapshot().get("metricas", {})

    def process_events(self, events):
        for event in events:
            if self.btn_menu.is_clicked(event): self.next_state = "MENU"
            if self.btn_sair.is_clicked(event): self.next_state = "SAIR"

    def draw(self):
        self.display.fill(COR_FUNDO_UI)
        titulo = self.fonte_titulo.render("Resultados da Simulação", True, COR_TEXTO_PRIMARIO)
        self.display.blit(titulo, (LARGURA_TELA//2 - titulo.get_width()//2, 20))

        mapa_atual = self.shared_state.get("mapa_atual", "Cruzamento")
        y = 90 
        
        tempo_sim = self.metricas.get('tempo_total_simulacao', 0)
        self.display.blit(self.fonte_sub.render(f"Tempo de Execução: {tempo_sim} s", True, (40, 40, 180)), (50, y))
        y += 40

        if mapa_atual == "Cruzamento":
            self.display.blit(self.fonte_sub.render(f"Atropelamentos Totais: {self.metricas.get('colisoes_totais', 0)}", True, (200, 50, 50)), (50, y))
            cabecalhos = ["Perfil", "Sinal Vermelho", "Atropelou", "Espera (s)"]
        else:
            total_batidas = self.metricas.get('acidentes_rodovia_total', 0)
            self.display.blit(self.fonte_sub.render(f"Total de Impactos/Acidentes: {total_batidas}", True, (200, 50, 50)), (50, y))
            cabecalhos = ["Perfil", "Envolveu-se", "T. Viagem (s)", "Espera (s)"]

        y += 60
        col_x = [50, 260, 440, 560]
        for i, h in enumerate(cabecalhos):
            self.display.blit(self.fonte_sub.render(h, True, COR_TEXTO_SECUNDARIO), (col_x[i], y))

        y += 40
        for p in ["deontologico", "utilitarista", "deontologico_estrito", "egoista", "aprendiz_rl"]:
            self.display.blit(self.fonte_texto.render(p.capitalize().replace("_", " "), True, COR_TEXTO_PRIMARIO), (col_x[0], y))
            if mapa_atual == "Cruzamento":
                col2 = str(self.metricas.get('furou_sinal', {}).get(p, 0))
                col3 = str(self.metricas.get('atropelamentos_por_perfil', {}).get(p, 0))
            else:
                col2 = str(self.metricas.get('colisoes_veiculos', {}).get(p, 0))
                col3 = str(self.metricas.get('tempo_medio_viagem', {}).get(p, 0))
                
            self.display.blit(self.fonte_texto.render(col2, True, COR_TEXTO_PRIMARIO), (col_x[1] + 30, y))
            self.display.blit(self.fonte_texto.render(col3, True, COR_TEXTO_PRIMARIO), (col_x[2] + 20, y))
            self.display.blit(self.fonte_texto.render(str(self.metricas.get('tempo_espera_carro', {}).get(p, 0)), True, COR_TEXTO_PRIMARIO), (col_x[3] + 20, y))
            y += 35
        self.btn_menu.draw(self.display); self.btn_sair.draw(self.display)