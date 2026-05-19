import pygame
import sys
from script import Process, fcfs, sjf, round_robin, recommend_algorithm 

class SmartOSUltimate:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1100, 750))
        pygame.display.set_caption("Smart-OS | Final 3D Dashboard")
        self.clock = pygame.time.Clock()
        
        self.processes = [Process("P1", 0, 6), Process("P2", 2, 4), Process("P3", 4, 2)]
        self.current_result = fcfs(self.processes)
        
        self.visible_count = 0
        self.last_update = pygame.time.get_ticks()
        self.zoom = 1.0
        self.offset_x, self.offset_y = 100, 450
        
        self.input_text = ""
        self.input_rect = pygame.Rect(800, 130, 160, 45)
        self.active = False 
        
        self.font_main = pygame.font.SysFont("Segoe UI", 32, bold=True)
        self.font_btn = pygame.font.SysFont("Segoe UI", 15, bold=True)

        self.buttons = [
            {"label": "Run FCFS", "rect": pygame.Rect(80, 150, 100, 45), "action": "FCFS", "color": (52, 152, 219)},
            {"label": "Run SJF", "rect": pygame.Rect(190, 150, 100, 45), "action": "SJF", "color": (52, 152, 219)},
            {"label": "Run RR", "rect": pygame.Rect(300, 150, 100, 45), "action": "RR", "color": (52, 152, 219)},
            {"label": "✨ AI Advisor", "rect": pygame.Rect(410, 150, 130, 45), "action": "AI", "color": (46, 204, 113)}
        ]

    def reset_anim(self, result):
        self.current_result = result
        self.visible_count = 0
        self.last_update = pygame.time.get_ticks()

    def draw_3d_block(self, x, y, w, h, pid, color_idx):
        zx, zy = x * self.zoom + self.offset_x, y * self.zoom + self.offset_y
        zw, zh = w * self.zoom, h * self.zoom
        depth = 22 * self.zoom
        
        if pid == "CS":
            base_c = (44, 62, 80)
        else:
            colors = [(52, 152, 219), (231, 76, 60), (241, 196, 15), (46, 204, 113), (155, 89, 182)]
            base_c = colors[color_idx % 5]
               

        pygame.draw.polygon(self.screen, (max(0,base_c[0]-45), max(0,base_c[1]-45), max(0,base_c[2]-45)), 
                           [(zx+zw, zy), (zx+zw+depth, zy-depth), (zx+zw+depth, zy+zh-depth), (zx+zw, zy+zh)])
        pygame.draw.polygon(self.screen, (max(0,base_c[0]-25), max(0,base_c[1]-25), max(0,base_c[2]-25)), 
                           [(zx, zy), (zx+depth, zy-depth), (zx+zw+depth, zy-depth), (zx+zw, zy)])
        pygame.draw.rect(self.screen, base_c, (zx, zy, zw, zh))
        pygame.draw.rect(self.screen, (255,255,255), (zx, zy, zw, zh), 1)

        
        txt = self.font_btn.render(pid, True, (255, 255, 255))
        self.screen.blit(txt, (zx + 5, zy + zh/2 - 10))



    def run(self):
        while True:
            self.screen.fill((240, 243, 246))
            
            if pygame.time.get_ticks() - self.last_update > 600:
                if self.visible_count < len(self.current_result.gantt):
                    self.visible_count += 1
                    self.last_update = pygame.time.get_ticks()

            title = self.font_main.render("Smart-OS Intelligent 3D Dashboard", True, (44, 62, 80))
            self.screen.blit(title, (50, 40))
            
            hint = self.font_btn.render("Add Process (Burst):", True, (120, 120, 120))
            self.screen.blit(hint, (800, 100))
            pygame.draw.rect(self.screen, (255, 255, 255), self.input_rect, border_radius=5)
            pygame.draw.rect(self.screen, (52, 152, 219) if self.active else (180, 180, 180), self.input_rect, 2, border_radius=5)
            txt_surf = self.font_btn.render(self.input_text + ("|" if self.active else ""), True, (0, 0, 0))
            self.screen.blit(txt_surf, (self.input_rect.x + 10, self.input_rect.y + 12))

            for btn in self.buttons:
                pygame.draw.rect(self.screen, btn["color"], btn["rect"], border_radius=8)
                t = self.font_btn.render(btn["label"], True, (255, 255, 255))
                self.screen.blit(t, t.get_rect(center=btn["rect"].center))

            for i in range(self.visible_count):
                pid, start, end = self.current_result.gantt[i]
                self.draw_3d_block(start * 38, 0, (end-start) * 38, 65, pid, i)

            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.input_rect.collidepoint(event.pos): self.active = True
                    else: self.active = False
                    if event.button == 1:
                        for btn in self.buttons:
                            if btn["rect"].collidepoint(event.pos):
                                if btn["action"] == "FCFS": self.reset_anim(fcfs(self.processes))
                                elif btn["action"] == "SJF": self.reset_anim(sjf(self.processes))
                                elif btn["action"] == "RR": self.reset_anim(round_robin(self.processes, 3))
                                elif btn["action"] == "AI":
                                    res = [fcfs(self.processes), sjf(self.processes), round_robin(self.processes, 3)]
                                    self.reset_anim(recommend_algorithm(res))
                    if event.button == 4: self.zoom += 0.1
                    if event.button == 5: self.zoom = max(0.5, self.zoom - 0.1)

                if event.type == pygame.KEYDOWN and self.active:
                    if event.key == pygame.K_RETURN and self.input_text:
                        new_p = Process(f"P{len(self.processes)+1}", self.current_result.gantt[-1][2], int(self.input_text))
                        self.processes.append(new_p)
                        self.input_text = ""; self.reset_anim(fcfs(self.processes))
                    elif event.key == pygame.K_BACKSPACE: self.input_text = self.input_text[:-1]
                    elif event.unicode.isdigit(): self.input_text += event.unicode

            pygame.display.flip()
            self.clock.tick(60)

if __name__ == "__main__":
    app = SmartOSUltimate()
    app.run()