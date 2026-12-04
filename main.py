import pygame

pygame.init()

WIDTH, HEIGHT = 960, 540
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Glitch Platformer")
clock = pygame.time.Clock()

player = pygame.Rect(100, 400, 40, 60)  # x, y, width, height
SPEED = 5

running = True
while running:
    # 1. Handle events (like clicking the close button)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 2. Update the game (move things)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.x -= SPEED
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.x += SPEED

    # 3. Draw everything
    screen.fill((20, 20, 30))
    pygame.draw.rect(screen, (240, 240, 240), player)
    pygame.display.flip()

    # 4. Lock the game to 60 frames per second
    clock.tick(FPS)

pygame.quit()