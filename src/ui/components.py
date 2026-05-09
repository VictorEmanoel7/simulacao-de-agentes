import pygame

class Botao:
    def __init__(self, x, y, largura, altura, texto, cor=(80, 100, 140), cor_hover=(100, 130, 180), font_size=42):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.texto = texto
        self.cor = cor
        self.cor_hover = cor_hover
        self.fonte = pygame.font.Font(None, font_size)

    def draw(self, tela):
        pos_mouse = pygame.mouse.get_pos()
        cor_atual = self.cor_hover if self.rect.collidepoint(pos_mouse) else self.cor
        pygame.draw.rect(tela, cor_atual, self.rect, border_radius=8)
        surf_texto = self.fonte.render(self.texto, True, (255, 255, 255))
        rect_texto = surf_texto.get_rect(center=self.rect.center)
        tela.blit(surf_texto, rect_texto)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)

class ContadorUI:
    def __init__(self, x, y, label, dict_ref, chave, min_val=0, max_val=15):
        self.x, self.y = x, y
        self.label = label
        self.dict_ref = dict_ref
        self.chave = chave
        self.min_val = min_val
        self.max_val = max_val
        self.fonte = pygame.font.Font(None, 36)
        
        self.btn_menos = Botao(x + 350, y - 5, 40, 40, "-", font_size=40)
        self.btn_mais = Botao(x + 450, y - 5, 40, 40, "+", font_size=40)

    def draw(self, tela):
        tela.blit(self.fonte.render(self.label, True, (40, 40, 40)), (self.x, self.y))
        self.btn_menos.draw(tela)
        tela.blit(self.fonte.render(str(self.dict_ref[self.chave]), True, (30, 30, 30)), (self.x + 410, self.y))
        self.btn_mais.draw(tela)

    def handle_event(self, event):
        if self.btn_menos.is_clicked(event) and self.dict_ref[self.chave] > self.min_val:
            self.dict_ref[self.chave] -= 1
        if self.btn_mais.is_clicked(event) and self.dict_ref[self.chave] < self.max_val:
            self.dict_ref[self.chave] += 1