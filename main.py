import pygame
import random
import os

# ==================== INICIALIZAÇÃO ====================
pygame.mixer.init()
pygame.init()
pygame.display.set_caption("Space Shooter - Demo Trabalho")

# ==================== CAMINHOS (ROBUSTO) ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# ==================== CLASSE DE ASSETS ====================
class AssetManager:
    def __init__(self):
        self.images = {}
        self.sounds = {}
        self.background = None

    def load_image(self, filename, size=None):
        path = os.path.join(ASSETS_DIR, filename)
        if filename in self.images:
            return self.images[filename]
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                if size:
                    img = pygame.transform.scale(img, size)
                self.images[filename] = img
                return img
            except:
                pass
        return None

    def load_sound(self, filename):
        path = os.path.join(ASSETS_DIR, filename)
        if filename in self.sounds:
            return self.sounds[filename]
        if os.path.exists(path):
            try:
                sound = pygame.mixer.Sound(path)
                self.sounds[filename] = sound
                return sound
            except:
                pass
        return None

    def load_background(self, filename, screen_size):
        path = os.path.join(ASSETS_DIR, filename)
        if self.background:
            return self.background
        if os.path.exists(path):
            try:
                bg = pygame.image.load(path).convert()
                bg = pygame.transform.scale(bg, screen_size)
                self.background = bg
                return bg
            except:
                pass
        return None


# ==================== CLASSES DO JOGO ====================
class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = -10
        self.radius = 4
        self.color = (255, 255, 0)

    def update(self):
        self.y += self.speed

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)

    def is_off_screen(self, height):
        return self.y < -10


class Enemy:
    def __init__(self, x, y, image=None):
        self.x = x
        self.y = y
        self.speed = 4
        self.width = 40
        self.height = 40
        self.image = image
        self.color = (255, 0, 0)

    def update(self):
        self.y += self.speed

    def draw(self, surface):
        if self.image:
            surface.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))

    def is_off_screen(self, height):
        return self.y > height

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Player:
    def __init__(self, x, y, image=None):
        self.x = x
        self.y = y
        self.speed = 6
        self.width = 45
        self.height = 60
        self.image = image
        self.color = (255, 255, 255)
        self.last_shot_time = 0
        self.shot_cooldown = 180

    def move(self, keys, w, h):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < w - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < h - self.height:
            self.y += self.speed

    def can_shoot(self, current_time):
        return current_time - self.last_shot_time >= self.shot_cooldown

    def shoot(self, current_time):
        self.last_shot_time = current_time
        return Bullet(self.x + self.width // 2 - 4, self.y)

    def draw(self, surface):
        if self.image:
            surface.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


# ==================== CLASSE PRINCIPAL ====================
class Game:
    def __init__(self):
        self.width = 800
        self.height = 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "menu"  # menu / playing / game_over

        self.assets = AssetManager()
        self.load_assets()

        # Elementos do jogo
        self.player = Player(
            self.width // 2 - 22,
            self.height - 100,
            self.assets.load_image("Player1.png", (45, 60)),
        )
        self.bullets = []
        self.enemies = []
        self.score = 0
        self.lives = 3

        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 45

        # Efeitos (usando seus arquivos)
        self.shoot_sound = self.assets.load_sound("Score.mp3")
        self.explode_sound = self.assets.load_sound("Score.mp3")

    def load_assets(self):
        # Fundo e inimigo (usando seus arquivos)
        self.assets.load_background("Level1Bg6.png", (self.width, self.height))
        self.assets.load_image("Player2.png", (40, 40))  # inimigo

    def reset_game(self):
        self.player = Player(
            self.width // 2 - 22,
            self.height - 100,
            self.assets.load_image("Player1.png", (45, 60)),
        )
        self.bullets.clear()
        self.enemies.clear()
        self.score = 0
        self.lives = 3
        self.enemy_spawn_timer = 0

    def draw_menu(self):
        bg = self.assets.background
        if bg:
            self.screen.blit(bg, (0, 0))
        else:
            self.screen.fill((0, 0, 0))

        font_big = pygame.font.SysFont("bahnschrift", 60)
        font_small = pygame.font.SysFont("comicsansms", 30)

        title = font_big.render("SPACE SHOOTER", True, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 120))

        start = font_small.render("Pressione ENTER para começar", True, (0, 255, 0))
        self.screen.blit(start, (self.width // 2 - start.get_width() // 2, 280))

        controls = font_small.render("← → ↑ ↓  = Mover nave", True, (200, 200, 255))
        self.screen.blit(controls, (self.width // 2 - controls.get_width() // 2, 340))

        shoot = font_small.render("ESPAÇO     = Atirar", True, (200, 200, 255))
        self.screen.blit(shoot, (self.width // 2 - shoot.get_width() // 2, 380))

        quit_text = font_small.render("Q = Sair", True, (255, 100, 100))
        self.screen.blit(quit_text, (self.width // 2 - quit_text.get_width() // 2, 460))

    def draw_hud(self):
        font = pygame.font.SysFont("comicsansms", 30)
        score_text = font.render(f"Pontos: {self.score}", True, (255, 255, 255))
        lives_text = font.render(f"Vidas: {self.lives}", True, (255, 100, 100))
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (self.width - 180, 10))

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            keys = pygame.key.get_pressed()

            if self.state == "menu":
                self.draw_menu()
                if keys[pygame.K_RETURN] or keys[pygame.K_KP_ENTER]:
                    self.state = "playing"
                    self.reset_game()
                if keys[pygame.K_q]:
                    self.running = False

            elif self.state == "playing":
                # === MOVIMENTO E TIRO ===
                self.player.move(keys, self.width, self.height)

                current_time = pygame.time.get_ticks()
                if keys[pygame.K_SPACE] and self.player.can_shoot(current_time):
                    bullet = self.player.shoot(current_time)
                    self.bullets.append(bullet)
                    if self.shoot_sound:
                        self.shoot_sound.play()

                # Spawn inimigos
                self.enemy_spawn_timer += 1
                if self.enemy_spawn_timer >= self.enemy_spawn_interval:
                    x = random.randint(0, self.width - 40)
                    enemy = Enemy(x, -40, self.assets.images.get("Player2.png"))
                    self.enemies.append(enemy)
                    self.enemy_spawn_timer = 0

                # Atualiza balas e inimigos
                for bullet in self.bullets[:]:
                    bullet.update()
                    if bullet.is_off_screen(self.height):
                        self.bullets.remove(bullet)

                for enemy in self.enemies[:]:
                    enemy.update()
                    if enemy.is_off_screen(self.height):
                        self.enemies.remove(enemy)

                # Colisão bala x inimigo
                for bullet in self.bullets[:]:
                    bullet_rect = pygame.Rect(
                        bullet.x - bullet.radius,
                        bullet.y - bullet.radius,
                        bullet.radius * 2,
                        bullet.radius * 2,
                    )
                    for enemy in self.enemies[:]:
                        if bullet_rect.colliderect(enemy.get_rect()):
                            self.bullets.remove(bullet)
                            self.enemies.remove(enemy)
                            self.score += 10
                            if self.explode_sound:
                                self.explode_sound.play()
                            break

                # Colisão jogador x inimigo
                player_rect = self.player.get_rect()
                for enemy in self.enemies[:]:
                    if player_rect.colliderect(enemy.get_rect()):
                        self.enemies.remove(enemy)
                        self.lives -= 1
                        if self.explode_sound:
                            self.explode_sound.play()
                        if self.lives <= 0:
                            self.state = "game_over"

                # Desenho
                bg = self.assets.background
                if bg:
                    self.screen.blit(bg, (0, 0))
                else:
                    self.screen.fill((0, 0, 0))

                self.player.draw(self.screen)
                for b in self.bullets:
                    b.draw(self.screen)
                for e in self.enemies:
                    e.draw(self.screen)
                self.draw_hud()

            elif self.state == "game_over":
                bg = self.assets.background
                if bg:
                    self.screen.blit(bg, (0, 0))
                else:
                    self.screen.fill((0, 0, 0))

                font = pygame.font.SysFont("bahnschrift", 50)
                go = font.render("GAME OVER", True, (255, 0, 0))
                self.screen.blit(go, (self.width // 2 - go.get_width() // 2, 180))

                score = font.render(f"Pontos: {self.score}", True, (255, 255, 255))
                self.screen.blit(score, (self.width // 2 - score.get_width() // 2, 260))

                small = pygame.font.SysFont("comicsansms", 30)
                restart = small.render(
                    "ENTER = Jogar novamente   Q = Sair", True, (200, 200, 255)
                )
                self.screen.blit(restart, (self.width // 2 - restart.get_width() // 2, 380))

                if keys[pygame.K_RETURN]:
                    self.state = "playing"
                    self.reset_game()
                if keys[pygame.K_q]:
                    self.running = False

            pygame.display.flip()
            self.clock.tick(60)

        pygame.mixer.music.stop()
        pygame.quit()


# ==================== INÍCIO ====================
if __name__ == "__main__":
    game = Game()
    try:
        pygame.mixer.music.load(os.path.join(ASSETS_DIR, "Level2.mp3"))
        pygame.mixer.music.play(-1)
    except:
        pass
    game.run()