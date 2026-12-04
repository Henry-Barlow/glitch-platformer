import pygame

pygame.init()

WIDTH, HEIGHT = 960, 540
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Glitch Platformer")
clock = pygame.time.Clock()

# Player
player = pygame.Rect(40, 300, 40, 60)  # x, y, width, height
pos_y = float(player.y)
vel_y = 0.0
on_ground = False

# Tuning numbers
SPEED = 5
GRAVITY = 0.6
JUMP_STRENGTH = -13

# Level: every solid thing is a rectangle (x, y, width, height)
solids = [
    pygame.Rect(0, HEIGHT - 60, WIDTH, 60),  # floor
    pygame.Rect(120, 420, 40, 60),           # small block to bump into
    pygame.Rect(250, 400, 160, 20),          # platform 1
    pygame.Rect(480, 320, 160, 20),          # platform 2
    pygame.Rect(720, 240, 160, 20),          # platform 3
    pygame.Rect(-20, 0, 20, HEIGHT),         # invisible left wall
    pygame.Rect(WIDTH, 0, 20, HEIGHT),       # invisible right wall
]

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

    # --- Horizontal movement, then fix any overlaps ---
    keys = pygame.key.get_pressed()
    dx = 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        dx -= SPEED
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        dx += SPEED

    player.x += dx
    for solid in solids:
        if player.colliderect(solid):
            if dx > 0:
                player.right = solid.left   # moving right: stop at its left side
            elif dx < 0:
                player.left = solid.right   # moving left: stop at its right side

    # --- Vertical movement, then fix any overlaps ---
    vel_y += GRAVITY
    pos_y += vel_y
    player.y = round(pos_y)

    on_ground = False
    for solid in solids:
        if player.colliderect(solid):
            if vel_y > 0:                    # falling: land on top
                player.bottom = solid.top
                on_ground = True
            elif vel_y < 0:                  # rising: bonk head on the underside
                player.top = solid.bottom
            pos_y = float(player.y)
            vel_y = 0

    # 3. Draw everything
    screen.fill((20, 20, 30))
    for solid in solids:
        pygame.draw.rect(screen, (70, 70, 90), solid)
    pygame.draw.rect(screen, (240, 240, 240), player)
    pygame.display.flip()

    # 4. Lock the game to 60 frames per second
    clock.tick(FPS)

pygame.quit()