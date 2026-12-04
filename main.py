import pygame

pygame.init()

WIDTH, HEIGHT = 960, 540
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Glitch Platformer")
clock = pygame.time.Clock()

DEBUG = True  # True = purple outline on clippable blocks. Set False for the "real" game.

# Player
player = pygame.Rect(40, 300, 40, 60)  # x, y, width, height
pos_x = float(player.x)  # exact positions (Rects only hold whole numbers)
pos_y = float(player.y)
vel_x = 0.0
vel_y = 0.0
on_ground = False
coyote_timer = 0   # frames of "grace" left to jump after leaving a ledge
glitch_timer = 0   # frames left on the glitch flicker effect

# Tuning numbers (change these to adjust the feel)
MAX_SPEED = 6
ACCEL = 0.6          # speeding up on the ground
FRICTION = 0.5       # slowing down on the ground
AIR_ACCEL = 0.4      # steering in the air
AIR_FRICTION = 0.1   # slowing down in the air (low = floaty drift)
GRAVITY = 0.6
JUMP_STRENGTH = -13
JUMP_CUT = 3         # extra gravity when you let go of jump while rising
COYOTE_FRAMES = 6    # 6 frames = 0.1 seconds
CLIP_WINDOW = 10     # corner clip works if you overlap a corner by this many pixels or less
GLITCH_FRAMES = 15

JUMP_KEYS = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)
CROUCH_KEYS = (pygame.K_DOWN, pygame.K_s)

# Level: every solid thing is a rectangle (x, y, width, height)
clip_wall = pygame.Rect(600, 360, 24, 120)  # a wall you can corner clip through

solids = [
    pygame.Rect(0, HEIGHT - 60, WIDTH, 60),  # floor
    pygame.Rect(120, 420, 40, 60),           # small block
    pygame.Rect(250, 400, 140, 20),          # platform 1
    pygame.Rect(420, 320, 120, 20),          # platform 2
    clip_wall,
    pygame.Rect(720, 300, 160, 20),          # platform 3
    pygame.Rect(-20, 0, 20, HEIGHT),         # invisible left wall
    pygame.Rect(WIDTH, 0, 20, HEIGHT),       # invisible right wall
]
clip_blocks = [clip_wall]  # solids that allow the corner clip

running = True
while running:
    # 1. Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key in JUMP_KEYS and coyote_timer > 0:
                vel_y = JUMP_STRENGTH
                coyote_timer = 0  # use up the grace period so you can't jump twice

    # 2. Update the game
    keys = pygame.key.get_pressed()
    crouching = any(keys[k] for k in CROUCH_KEYS)
    jump_held = any(keys[k] for k in JUMP_KEYS)

    # --- Horizontal momentum ---
    move = 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        move -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        move += 1

    accel = ACCEL if on_ground else AIR_ACCEL
    friction = FRICTION if on_ground else AIR_FRICTION

    if move != 0:
        vel_x += move * accel
        vel_x = max(-MAX_SPEED, min(MAX_SPEED, vel_x))
    elif vel_x > 0:
        vel_x = max(0, vel_x - friction)
    elif vel_x < 0:
        vel_x = min(0, vel_x + friction)

    pos_x += vel_x
    player.x = round(pos_x)

    for solid in solids:
        if player.colliderect(solid):
            # How far do your feet or head poke into this block's top/bottom corner?
            feet_dip = player.bottom - solid.top
            head_dip = solid.bottom - player.top
            sliver = min(feet_dip, head_dip)

            if crouching and solid in clip_blocks and sliver <= CLIP_WINDOW:
                # CORNER CLIP: slip through to the other side, keep your speed
                if vel_x > 0:
                    player.left = solid.right
                elif vel_x < 0:
                    player.right = solid.left
                glitch_timer = GLITCH_FRAMES
            else:
                # Normal wall: stop against it
                if vel_x > 0:
                    player.right = solid.left
                elif vel_x < 0:
                    player.left = solid.right
                vel_x = 0
            pos_x = float(player.x)

    # --- Vertical movement with variable jump height ---
    gravity = GRAVITY
    if vel_y < 0 and not jump_held:
        gravity = GRAVITY * JUMP_CUT  # let go early = rise slows faster = shorter jump

    vel_y += gravity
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

    # --- Coyote time: refill while grounded, tick down once airborne ---
    if on_ground:
        coyote_timer = COYOTE_FRAMES
    else:
        coyote_timer = max(0, coyote_timer - 1)

    # 3. Draw everything
    screen.fill((20, 20, 30))
    for solid in solids:
        pygame.draw.rect(screen, (70, 70, 90), solid)
    if DEBUG:
        for block in clip_blocks:
            pygame.draw.rect(screen, (160, 60, 200), block, 2)

    if glitch_timer > 0:
        color = (255, 60, 220) if (glitch_timer // 2) % 2 else (60, 255, 240)
        glitch_timer -= 1
    elif crouching:
        color = (170, 200, 255)
    else:
        color = (240, 240, 240)
    pygame.draw.rect(screen, color, player)
    pygame.display.flip()

    # 4. Lock the game to 60 frames per second
    clock.tick(FPS)

pygame.quit()