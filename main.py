import pygame
import random
import os

# =======================
# CONSTANTS
# =======================
WIDTH = 1600
HEIGHT = 900
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (255, 0, 0)
GREEN = (0, 255, 0)

# =======================
# INITIALIZE
# =======================
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Helicopter Game")
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load helicopter frames
frames = [pygame.image.load(os.path.join(BASE_DIR, f'separated_frames/helicopter_{i}.png')) for i in range(1, 8)]

# Load sounds
helicopter_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, 'helicopter.wav'))
helicopter_sound.set_volume(0.008)
explosion_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, 'explosion.wav'))
explosion_sound.set_volume(0.1)

font_name = pygame.font.match_font('arial')

# =======================
# UTILITY FUNCTIONS
# =======================
def draw_text(surface, text, size, x, y, color=WHITE, shadow=True, bold=True):
    font = pygame.font.Font(font_name, size)
    if bold:
        font.set_bold(True)

    # Shadow behind text
    if shadow:
        shadow_surface = font.render(text, True, (0, 0, 0))
        shadow_rect = shadow_surface.get_rect()
        shadow_rect.midtop = (x + 3, y + 3)
        surface.blit(shadow_surface, shadow_rect)

    # Main text
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surface.blit(text_surface, text_rect)


def welcome_screen():
    screen.fill(BLACK)
    draw_text(screen, 'HELICOPTER GAME', 90, WIDTH / 2, HEIGHT / 6, GREEN)
    draw_text(screen, 'Press SPACE to Start', 55, WIDTH / 2, HEIGHT / 3, WHITE)
    draw_text(screen, 'Hold SPACE (or touch) to FLY UP', 40, WIDTH / 2, HEIGHT / 2.1, (200, 200, 200))
    pygame.display.flip()

    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()
                if event.key == pygame.K_SPACE:
                    waiting = False


# =======================
# SPRITES
# =======================
class Helicopter(pygame.sprite.Sprite):
    def __init__(self, frames):
        super().__init__()
        self.frames = frames
        self.index = 0
        self.image = frames[self.index]
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH / 2
        self.rect.centery = HEIGHT / 2
        self.vel = 0
        self.acc = 0
        self.friction = -0.2
        self.score = 0

    def update(self, keys, touching):
        self.score += 1
        self.index = (self.index + 1) % len(self.frames)
        self.image = self.frames[self.index]

        # Movement
        if keys[pygame.K_SPACE] or touching:
            self.acc = -1.2
            if not pygame.mixer.Channel(0).get_busy():
                pygame.mixer.Channel(0).play(helicopter_sound, loops=-1)
        else:
            self.acc = 1.2
            pygame.mixer.Channel(0).stop()

        # Physics
        self.acc += self.vel * self.friction
        self.vel += self.acc
        self.rect.y += self.vel + 0.5 * self.acc

        # Keep inside screen
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT
            self.vel = 0


class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, 'obstacle.png'))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = random.randrange(150, HEIGHT - self.rect.height - 150)
        self.speedx = 10

    def update(self):
        self.rect.x -= self.speedx
        if self.rect.right < 0:
            self.rect.x = WIDTH
            self.rect.y = random.randrange(150, HEIGHT - self.rect.height - 150)


class TopObstacle(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, 'obstacle.png'))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = random.randint(-100, 0)
        self.pace = 5

    def update(self):
        self.rect.x -= self.pace * 2
        if self.rect.right < 0:
            self.rect.x = WIDTH
            self.rect.y = random.randint(-100, 0)


class BottomObstacle(pygame.sprite.Sprite):
    def __init__(self, x):
        super().__init__()
        self.image = pygame.image.load(os.path.join(BASE_DIR, 'obstacle.png'))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = random.randint(HEIGHT - 140, HEIGHT - 50)
        self.pace = 5

    def update(self):
        self.rect.x -= self.pace * 2
        if self.rect.right < 0:
            self.rect.x = WIDTH
            self.rect.y = random.randint(HEIGHT - 140, HEIGHT - 50)


# =======================
# GAME OVER
# =======================
def game_over(helicopter):
    pygame.mixer.Channel(0).stop()
    explosion_sound.play()

    score = helicopter.score
    if not hasattr(game_over, "highscore"):
        game_over.highscore = 0
    if score > game_over.highscore:
        game_over.highscore = score

    screen.fill(BLACK)
    draw_text(screen, 'GAME OVER', 90, WIDTH / 2, HEIGHT / 6, RED)
    draw_text(screen, f'Your Score: {score}', 60, WIDTH / 2, HEIGHT / 3, WHITE)
    draw_text(screen, f'Highest Score: {game_over.highscore}', 50, WIDTH / 2, HEIGHT / 2, GREEN)
    draw_text(screen, 'Press SPACE to Restart', 45, WIDTH / 2, HEIGHT * 2 / 3, (200, 200, 200))
    pygame.display.flip()

    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()
                if event.key == pygame.K_SPACE:
                    waiting = False


# =======================
# MAIN LOOP
# =======================
def main():
    while True:
        welcome_screen()

        helicopter = Helicopter(frames)
        obstacles = pygame.sprite.Group()
        top_obs = pygame.sprite.Group()
        bottom_obs = pygame.sprite.Group()

        # Middle obstacles
        obstacle_x = [WIDTH / 3 + WIDTH, WIDTH * 2 / 3 + WIDTH, WIDTH + WIDTH]
        for x in obstacle_x:
            obstacles.add(Obstacle(x))

        # Continuous mountains
        for x in range(0, WIDTH + 100, 50):
            top_obs.add(TopObstacle(x))
            bottom_obs.add(BottomObstacle(x))

        all_sprites = pygame.sprite.Group()
        all_sprites.add(helicopter)

        touching = False

        while True:
            clock.tick(FPS)
            keys = pygame.key.get_pressed()

            if keys[pygame.K_ESCAPE]:
                pygame.quit()
                exit()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    touching = True
                elif event.type == pygame.MOUSEBUTTONUP:
                    touching = False

            all_sprites.update(keys, touching)
            obstacles.update()
            top_obs.update()
            bottom_obs.update()

            screen.fill(BLACK)
            obstacles.draw(screen)
            top_obs.draw(screen)
            bottom_obs.draw(screen)
            all_sprites.draw(screen)

            # Collision
            if pygame.sprite.spritecollideany(helicopter, obstacles) or \
               pygame.sprite.spritecollideany(helicopter, top_obs) or \
               pygame.sprite.spritecollideany(helicopter, bottom_obs):
                game_over(helicopter)
                break

            draw_text(screen, f'Score: {helicopter.score}', 35, WIDTH - 150, 10, WHITE)

            pygame.display.flip()

if __name__ == "__main__":
    main()
