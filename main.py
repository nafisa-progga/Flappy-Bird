import pygame
from sys import exit
import random

# Game variables
win_width = 500
win_height = 700

# Pipes list: [top_pipes, bottom_pipes]
pipes = [[], []]
speed = 2

ground_x = 0
ground_y = 550

pipe_width = 64
pipe_heigth = 600

bird_x = 50
bird_y = 280
bird_width = 34
bird_heigth = 24

bird_velocity_y = 0
gravity = 0.3

score = 0
high_score = 0

game_started = False
game_over = False

# Initialize pygame
pygame.init()
window = pygame.display.set_mode((win_width, win_height))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()
fps = 60

# Fonts
font = pygame.font.Font(None, 50)

# Game images
background_image = pygame.image.load("assets/background.png")
ground = pygame.image.load("assets/ground.png")
bird_img = pygame.image.load("assets/bird_mid.png")

pipe_image_top = pygame.image.load("assets/pipe_top.png")
pipe_top_img = pygame.transform.scale(pipe_image_top, (pipe_width, pipe_heigth))
pipe_image_bottom = pygame.image.load("assets/pipe_bottom.png")
pipe_bottom_img = pygame.transform.scale(pipe_image_bottom, (pipe_width, pipe_heigth))


# Bird class
class Bird(pygame.Rect):
    def __init__(self, img):
        pygame.Rect.__init__(self, bird_x, bird_y, bird_width, bird_heigth)
        self.img = img
        self.rect = self.img.get_rect(topleft=(bird_x, bird_y))
        self.alive = True


# Pipe class
class Pipe(pygame.Rect):
    def __init__(self, img, x, y):
        self.img = img
        self.x = x
        self.y = y
        self.passed = False
        self.rect = self.img.get_rect(topleft=(x, y))

    def move(self, speed):
        self.x -= speed
        self.rect.x = self.x


# Create pipes
def create_pipes():
    if not bird.alive:
        return

    gap = 150
    min_height = 50
    max_height = 400
    top_pipe_height = random.randint(min_height, max_height)

    pipe_top = Pipe(pipe_top_img, x=win_width, y=top_pipe_height - pipe_heigth)
    pipe_bottom = Pipe(pipe_bottom_img, x=win_width, y=top_pipe_height + gap)

    pipes[0].append(pipe_top)
    pipes[1].append(pipe_bottom)


# Collision check
def check_collision():
    if bird.y + bird_heigth >= ground_y:
        bird.alive = False
        return True

    for pipe in pipes[0] + pipes[1]:
        if bird.rect.colliderect(pipe.rect):
            bird.alive = False
            return True

    return False


# Update score
def update_score():
    global score, high_score
    for top_pipe, bottom_pipe in zip(pipes[0], pipes[1]):
        if not top_pipe.passed and bird.x > top_pipe.x + pipe_width:
            top_pipe.passed = True
            bottom_pipe.passed = True
            score += 1
            if score > high_score:
                high_score = score


# Move pipes, ground, and bird
def move(speed):
    global bird_velocity_y, ground_x, game_over

    if bird.alive and game_started:
        bird_velocity_y += gravity
        bird.y += bird_velocity_y
        bird.y = max(bird.y, 0)
        bird.rect.y = bird.y

        for pipe in pipes[0] + pipes[1]:
            pipe.move(speed)

        while len(pipes[0]) > 0 and pipes[0][0].x + pipe_width < 0:
            pipes[0].pop(0)
        while len(pipes[1]) > 0 and pipes[1][0].x + pipe_width < 0:
            pipes[1].pop(0)

        ground_x -= speed
        if ground_x <= -win_width:
            ground_x = 0

        update_score()

    if check_collision():
        game_over = True


# Draw everything
def draw():
    window.blit(background_image, (0, 0))

    for pipe in pipes[0]:
        window.blit(pipe.img, (pipe.x, pipe.y))
    for pipe in pipes[1]:
        window.blit(pipe.img, (pipe.x, pipe.y))

    window.blit(ground, (ground_x, ground_y))
    window.blit(ground, (ground_x + win_width, ground_y))
    window.blit(bird.img, (bird.x, bird.y))

    # Scores
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    high_score_text = font.render(f"High: {high_score}", True, (255, 255, 0))
    window.blit(score_text, (20, 20))
    window.blit(high_score_text, (20, 60))

    if not game_started and bird.alive:
        start_text = font.render("Press SPACE OR ENTER to start", True, (255, 255, 255))
        window.blit(start_text, (win_width // 2 - 150, win_height // 2 - 50))

    if game_over:
        game_over_text = font.render("Game Over", True, (255, 50, 50))
        restart_text = font.render("Press R to Restart", True, (255, 165, 0))  # Orange
        window.blit(game_over_text, (win_width // 2 - 100, win_height // 2 - 70))
        window.blit(restart_text, (win_width // 2 - 150, win_height // 2 - 20))


# Restart game
def restart_game():
    global pipes, bird_velocity_y, bird, score, game_started, game_over, ground_x
    global high_score
    high_score = max(high_score, score)  # keep best score
    score = 0
    bird_velocity_y = 0
    pipes = [[], []]
    bird = Bird(bird_img)
    game_started = False
    game_over = False
    ground_x = 0


# Game loop
bird = Bird(bird_img)
run = True
create_pipe_timer = pygame.USEREVENT + 0
pygame.time.set_timer(create_pipe_timer, 1500) # In every 1.5 sec pipe is created

while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            # Reset high score when quitting
            high_score = 0
            run = False
            pygame.quit()
            exit()

        if event.type == create_pipe_timer and game_started and bird.alive:
            create_pipes()

        if event.type == pygame.KEYDOWN:
            if event.key in ( pygame.K_SPACE, pygame.K_KP_ENTER) :
                if not game_started:
                    game_started = True
                if bird.alive:
                    bird_velocity_y = -5
            elif event.key == pygame.K_r and game_over:
                restart_game()

    move(speed)
    draw()
    pygame.display.update()
    clock.tick(fps)
