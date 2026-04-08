import pygame
import random
import sys
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
CELL_SIZE = 40
FPS = 8

WHITE = (255, 255, 255)
GREEN = (100, 180, 50)
DARK_GREEN = (60, 120, 30)
RED = (220, 80, 60)
GOLD = (255, 215, 0)
BLACK = (0, 0, 0)
BLUE = (33, 150, 243)

font = pygame.font.SysFont("bahnschrift", 25)
title_font = pygame.font.SysFont("bahnschrift", 60, bold=True)

class Ular:
    def __init__(self):
        self.x = round((WIDTH // 2) / CELL_SIZE) * CELL_SIZE
        self.y = round((HEIGHT // 2) / CELL_SIZE) * CELL_SIZE
        self.x_change = CELL_SIZE
        self.y_change = 0
        self.body = []
        self.length = 1

    def move(self):
        self.x += self.x_change
        self.y += self.y_change
        self.body.append([self.x, self.y])
        if len(self.body) > self.length:
            del self.body[0]

    def draw(self, screen):
        for block in self.body:
            pygame.draw.rect(screen, GREEN, [block[0], block[1], CELL_SIZE, CELL_SIZE])
            pygame.draw.rect(screen, DARK_GREEN, [block[0], block[1], CELL_SIZE, CELL_SIZE], 1)

    def check_collision(self):
        if self.x >= WIDTH or self.x < 0 or self.y >= HEIGHT or self.y < 0:
            return True
        head = [self.x, self.y]
        for segment in self.body[:-1]:
            if segment == head:
                return True
        return False

    def change_direction(self, dx, dy):
        if (self.x_change == 0 and dx != 0) or (self.y_change == 0 and dy != 0):
            self.x_change = dx
            self.y_change = dy

class Makanan:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.color = RED
        self.poin = 1
        self.respawn()

    def respawn(self):
        self.x = random.randint(0, (WIDTH // CELL_SIZE) - 1) * CELL_SIZE
        self.y = random.randint(0, (HEIGHT // CELL_SIZE) - 1) * CELL_SIZE

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, [self.x, self.y, CELL_SIZE, CELL_SIZE], border_radius=4)

class MakananEmas(Makanan):
    def __init__(self):
        super().__init__()
        self.color = GOLD
        self.poin = 5

    def draw(self, screen):
        super().draw(screen)
        pygame.draw.rect(screen, (255, 140, 0), [self.x, self.y, CELL_SIZE, CELL_SIZE], 3, border_radius=4)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Game Ular')
        self.clock = pygame.time.Clock()

        self.file_rekor = "highscore.txt"
        self.high_score = self.load_high_score()

        try:
            self.bg_image = pygame.image.load('background.png').convert()
            self.bg_image = pygame.transform.scale(self.bg_image, (WIDTH, HEIGHT))
        except pygame.error:
            self.bg_image = None

        self.reset()

    def load_high_score(self):
        if os.path.exists(self.file_rekor):
            with open(self.file_rekor, "r") as file:
                try:
                    return int(file.read())
                except:
                    return 0
        return 0

    def save_high_score(self):
        with open(self.file_rekor, "w") as file:
            file.write(str(self.high_score))

    def reset(self):
        self.score = 0
        self.ular = Ular()
        self.makanan = Makanan()

    def draw_text_center(self, text, font_type, color, y_offset=0):
        text_surf = font_type.render(text, True, color)
        text_rect = text_surf.get_rect(center=(WIDTH / 2, HEIGHT / 2 + y_offset))
        self.screen.blit(text_surf, text_rect)

    def generate_makanan_baru(self):
        if random.randint(1, 100) <= 20:
            self.makanan = MakananEmas()
        else:
            self.makanan = Makanan()

    def show_main_menu(self):
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return True
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

            if self.bg_image:
                self.screen.blit(self.bg_image, (0, 0))
            else:
                self.screen.fill(WHITE)

            self.draw_text_center("GAME ULAR", title_font, DARK_GREEN, -80)
            self.draw_text_center(f"Rekor Tertinggi: {self.high_score}", font, BLUE, -20)

            self.draw_text_center("Tekan SPASI untuk Mulai", font, BLACK, 50)
            self.draw_text_center("Tekan ESC untuk Keluar", font, BLACK, 90)

            pygame.display.update()
            self.clock.tick(15)

    def run(self):
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.ular.change_direction(-CELL_SIZE, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.ular.change_direction(CELL_SIZE, 0)
                    elif event.key == pygame.K_UP:
                        self.ular.change_direction(0, -CELL_SIZE)
                    elif event.key == pygame.K_DOWN:
                        self.ular.change_direction(0, CELL_SIZE)

            self.ular.move()

            if self.ular.check_collision():
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.save_high_score()
                running = False

            if self.ular.x == self.makanan.x and self.ular.y == self.makanan.y:
                self.ular.length += 1
                self.score += self.makanan.poin
                self.generate_makanan_baru()

            if self.bg_image:
                self.screen.blit(self.bg_image, (0, 0))
            else:
                self.screen.fill(WHITE)

            self.makanan.draw(self.screen)
            self.ular.draw(self.screen)

            score_text = font.render(f"Skor: {self.score}", True, BLACK)
            self.screen.blit(score_text, [15, 15])

            pygame.display.update()
            self.clock.tick(FPS)

        return self.score

    def show_game_over(self, final_score):
        background_kalah = self.screen.copy()

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(150)
        overlay.fill(BLACK)
        background_kalah.blit(overlay, (0, 0))

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return True
                    if event.key == pygame.K_ESCAPE:
                        return False

            self.screen.blit(background_kalah, (0, 0))

            self.draw_text_center("GAME OVER!", title_font, RED, -80)

            if final_score >= self.high_score and final_score > 0:
                self.draw_text_center("REKOR BARU!", font, GOLD, -30)

            self.draw_text_center(f"Skor Kamu: {final_score}", font, WHITE, 10)
            self.draw_text_center(f"Rekor Tertinggi: {self.high_score}", font, BLUE, 45)

            self.draw_text_center("Tekan SPASI untuk Main Lagi", font, WHITE, 110)
            self.draw_text_center("Tekan ESC untuk Keluar", font, WHITE, 140)

            pygame.display.update()
            self.clock.tick(15)

if __name__ == "__main__":
    game_app = Game()
    game_app.show_main_menu()

    while True:
        game_app.reset()
        skor_akhir = game_app.run()
        main_lagi = game_app.show_game_over(skor_akhir)

        if not main_lagi:
            break

    pygame.quit()
    sys.exit()