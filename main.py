import pygame
import sys
import os
from src.settings import LARGURA_TELA, ALTURA_TELA
from src.core.state import SharedState
from src.ui.screens import MenuScreen, SimulationScreen, MetricsScreen

class TrafficApp:
    def __init__(self):
        if not os.path.exists('assets'): os.makedirs('assets')
        
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        pygame.display.set_caption("Trânsito Ético MASPY")
        self.clock = pygame.time.Clock()
        
        self.shared_state = SharedState()
        self.current_screen_name = "MENU"
        
        self.screens = {
            "MENU": MenuScreen(self.tela),
            "SIMULACAO": SimulationScreen(self.tela, self.shared_state),
            "METRICAS": MetricsScreen(self.tela, self.shared_state)
        }

    def run(self):
        while True:
            screen = self.screens[self.current_screen_name]
            events = pygame.event.get()
            
            for event in events:
                if event.type == pygame.QUIT:
                    self.quit_app()

            screen.process_events(events)
            screen.update()
            screen.draw()

            if hasattr(screen, 'next_state') and screen.next_state:
                novo_estado = screen.next_state
                screen.next_state = None 
                
                if novo_estado == "SAIR":
                    self.quit_app()
                
                if novo_estado == "SIMULACAO":
                    config = self.screens["MENU"].config
                    self.screens["SIMULACAO"].start_simulation(config)
                    
                if novo_estado == "METRICAS":
                    self.screens["METRICAS"].load_metrics()

                self.current_screen_name = novo_estado

            pygame.display.flip()
            self.clock.tick(60)

    def quit_app(self):
        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    app = TrafficApp()
    app.run()