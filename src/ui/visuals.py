import pygame
import math
import os
import time
from src.settings import *

class VisualCarro:
    def __init__(self, x, y, cor_fallback, caminho_imagem):
        try:
            self.imagem_original = pygame.image.load(caminho_imagem).convert_alpha()
            self.imagem_original = pygame.transform.scale(self.imagem_original, (LARGURA_CARRO, ALTURA_CARRO))
        except:
            self.imagem_original = pygame.Surface((LARGURA_CARRO, ALTURA_CARRO), pygame.SRCALPHA)
            self.imagem_original.fill(cor_fallback)
            
        self.imagem = self.imagem_original.copy()
        self.rect = self.imagem.get_rect(center=(x, y))
        self.pos_x, self.pos_y = float(x), float(y)
        self.id_agente_completo = ""
        self.angulo_atual, self.angulo_alvo = 0.0, 0.0
        self.fonte_id = pygame.font.Font(None, 24)
        self.colidiu = False
        self.tempo_colisao = 0
        self.esta_parado = True

    def set_angulo_inicial(self, angulo):
        self.angulo_atual = self.angulo_alvo = float(angulo) if angulo else 0.0

    def registrar_colisao(self):
        self.colidiu = True
        self.tempo_colisao = 60 

    def update(self, nova_posicao, novo_angulo_alvo):
        if self.colidiu:
            self.tempo_colisao -= 1
            if self.tempo_colisao <= 0: self.colidiu = False

        if nova_posicao:
            nx, ny = nova_posicao
            dx = nx - self.pos_x
            dy = ny - self.pos_y
            distancia_alvo = math.hypot(dx, dy)

            if distancia_alvo > 60:
                self.pos_x, self.pos_y = float(nx), float(ny)
                self.esta_parado = False
            else:
                self.pos_x += dx * 0.15
                self.pos_y += dy * 0.15
                self.esta_parado = distancia_alvo < 0.5 
                
            self.rect.center = (int(self.pos_x), int(self.pos_y))
            
        if novo_angulo_alvo is not None: 
            self.angulo_alvo = float(novo_angulo_alvo)
            
        diff = (self.angulo_alvo - self.angulo_atual + 180) % 360 - 180
        if abs(diff) < 1.0: 
            self.angulo_atual = self.angulo_alvo
        else: 
            self.angulo_atual = (self.angulo_atual + diff * 0.1) % 360

    def draw(self, tela):
        self.imagem = pygame.transform.rotate(self.imagem_original, self.angulo_atual)
        rect_img = self.imagem.get_rect(center=self.rect.center)
        tela.blit(self.imagem, rect_img)
        
        if self.colidiu:
            pygame.draw.rect(tela, (255, 0, 0), rect_img, 2)
        
        if self.id_agente_completo:
            mapa_numeros = {"deontologico_estrito": "3", "aprendiz_rl": "5", "deontologico": "1", "utilitarista": "2", "egoista": "4"}
            numero = ""
            for chave, num in mapa_numeros.items():
                if f"_{chave}_" in self.id_agente_completo:
                    numero = num
                    break
                    
            if numero:
                surf_num = self.fonte_id.render(numero, True, (0, 0, 0))
                bg_rect = surf_num.get_rect(center=rect_img.center)
                pygame.draw.rect(tela, (255, 255, 255), bg_rect.inflate(6, 6), border_radius=4)
                pygame.draw.rect(tela, (0, 0, 0), bg_rect.inflate(6, 6), width=1, border_radius=4)
                tela.blit(surf_num, bg_rect)

class VisualSemaforo:
    def __init__(self, x, y):
        self.estado = 'vermelho'
        self.rect = pygame.Rect(x, y, 15, 40)
        self.cores = {"vermelho": COR_SEMAFORO_VERMELHO, "amarelo": COR_SEMAFORO_AMARELO, "verde": COR_SEMAFORO_VERDE}

    def update(self, novo_estado):
        if novo_estado: self.estado = novo_estado

    def draw(self, tela):
        pygame.draw.rect(tela, (50, 50, 50), self.rect)
        pygame.draw.circle(tela, self.cores["vermelho"] if self.estado == "vermelho" else COR_SEMAFORO_DESLIGADO, (self.rect.centerx, self.rect.y + 10), 5)
        pygame.draw.circle(tela, self.cores["amarelo"] if self.estado == "amarelo" else COR_SEMAFORO_DESLIGADO, (self.rect.centerx, self.rect.y + 20), 5)
        pygame.draw.circle(tela, self.cores["verde"] if self.estado == "verde" else COR_SEMAFORO_DESLIGADO, (self.rect.centerx, self.rect.y + 30), 5)

class VisualPedestre:
    def __init__(self, x, y, cor):
        self.cor_original = cor
        self.raio = RAIO_PEDESTRE
        self.colidiu = False
        self.tempo_colisao = 0
        self.id_agente_completo = ""
        self.esta_esperando = False
        self.sprites, self.index_atual, self.angulo = [], 0, 0
        self.tempo_ultimo_frame = time.time()
        
        try:
            ip = pygame.transform.scale(pygame.image.load(os.path.join('assets', 'pedestre_parado.png')).convert_alpha(), (int(self.raio*2.5), int(self.raio*2.5)))
            ia = pygame.transform.scale(pygame.image.load(os.path.join('assets', 'pedestre_andando.png')).convert_alpha(), (int(self.raio*2.5), int(self.raio*2.5)))
            self.sprites = [ip, ia]
            self.tem_animacao = True
        except: 
            self.tem_animacao = False
            
        self.rect = pygame.Rect(x - self.raio, y - self.raio, self.raio * 2, self.raio * 2)
        self.x_anterior, self.y_anterior = x, y

    def update(self, nova_posicao, esta_esperando=False):
        if nova_posicao:
            nx, ny = map(int, nova_posicao)
            self.rect.center = (nx, ny)
            if self.tem_animacao:
                dx, dy = nx - self.x_anterior, ny - self.y_anterior
                if abs(dx) > 0 or abs(dy) > 0:
                    self.angulo = math.degrees(math.atan2(-dy, dx)) - 90
                    agora = time.time()
                    if agora - self.tempo_ultimo_frame > 0.5:
                        self.index_atual = 1 if self.index_atual == 0 else 0
                        self.tempo_ultimo_frame = agora
                else: 
                    self.index_atual = 0
                self.x_anterior, self.y_anterior = nx, ny
        self.esta_esperando = esta_esperando
        if self.colidiu:
            self.tempo_colisao -= 1
            if self.tempo_colisao <= 0: self.colidiu = False

    def draw(self, tela):
        if self.tem_animacao:
            img_rot = pygame.transform.rotate(self.sprites[self.index_atual], self.angulo)
            tela.blit(img_rot, img_rot.get_rect(center=self.rect.center))
            if self.colidiu: pygame.draw.circle(tela, COR_COLISAO_PEDESTRE, self.rect.center, self.raio, 2)
        else:
            cor = COR_COLISAO_PEDESTRE if self.colidiu else COR_PEDESTRE_ESPERANDO if self.esta_esperando else self.cor_original
            pygame.draw.circle(tela, cor, self.rect.center, self.raio)

    def registrar_colisao(self):
        self.colidiu = True
        self.tempo_colisao = 60