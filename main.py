import pygame

pygame.init()

WIDTH, HEIGHT = 960, 540
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Glitch Platformer")
clock = pygame.time.Clock()

# Player
player = pygame.Rect(100, 400, 40, 60)  # x, y, width, height
pos_y = float(player.y)  # exact vertical position (Rects can only hold whole numbers)
vel_y = 0.0              # vertical speed in pixels per frame
on_ground = False

# Tuning numbers (change these to adjust how the game feels)
SPEED = 5
GRAVITY = 0.6
JUMP_STRENGTH = -13

# Floor
floor = pygame.Rect(0, HEIGHT - 60, WIDTH, 60)

running = True
while running:
    # 1. Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w) and on_ground:
                vel_y = JUMP_STRENGTH

    # 2. Update the game
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.x -= SPEED
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.x += SPEED

    vel_y += GRAVITY        # gravity speeds you up downward every frame
    pos_y += vel_y          # speed moves you
    player.y = round(pos_y)

    # Landing on the floor
    if player.bottom >= floor.top:
        player.bottom = floor.top
        pos_y = float(player.y)
        vel_y = 0
        on_ground = True
    else:
        on_ground = False

    # 3. Draw everything
    screen.fill((20, 20, 30))
    pygame.draw.rect(screen, (70, 70, 90), floor)
    pygame.draw.rect(screen, (240, 240, 240), player)
    pygame.display.flip()

    # 4. Lock the game to 60 frames per second
    clock.tick(FPS)

pygame.quit()