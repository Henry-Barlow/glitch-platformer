import random

import pygame

pygame.init()

WIDTH, HEIGHT = 960, 540
WORLD_W = 2500  # the level is wider than the screen; the camera scrolls
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Glitch Platformer")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

DEBUG = True  # True = shows outlines on glitch spots. Set False for the "real" game.

# Tuning numbers (change these to adjust the feel)
MAX_SPEED = 6
ACCEL = 1.5          # speeding up on the ground (higher = snappier)
FRICTION = 2.0       # slowing down on the ground (higher = stops faster)
TURN_ACCEL = 4.0     # reversing direction on the ground
AIR_ACCEL = 0.4      # steering in the air
AIR_FRICTION = 0.1   # slowing down in the air (low = floaty drift)
GRAVITY = 0.6        # gravity while rising
FALL_MULT = 1.4      # gravity is stronger while falling (heavier, less floaty)
MAX_FALL = 14        # terminal velocity: the fastest you can fall
JUMP_STRENGTH = -13
JUMP_CUT = 3         # extra gravity when you let go of jump while rising
COYOTE_FRAMES = 6    # jump still works this long after leaving a ledge
JUMP_BUFFER = 6      # a jump pressed this early before landing still counts
CLIP_WINDOW = 10     # corner clip works if you overlap a corner by this many pixels or less
DASH_SPEED = 12
DASH_FRAMES = 8      # a dash covers about 96 pixels
DASH_COOLDOWN = 30   # half a second
GLITCH_FRAMES = 15

# Avatar look (drawing only: none of this changes how you collide with things)
BODY_COLOR = (120, 210, 255)
CROUCH_COLOR = (80, 160, 230)
DASH_COLOR = (255, 220, 120)
GLITCH_COLORS = ((255, 60, 220), (60, 255, 240))

JUMP_KEYS = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)
CROUCH_KEYS = (pygame.K_DOWN, pygame.K_s)
DASH_KEYS = (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_k)

# ---------------- Level ----------------
# Every solid thing is a rectangle (x, y, width, height). The floor's top edge is y=480.

# Glitch 1: a slab hanging over the floor. The gap under it is 54 pixels, but you are
# 60 tall, so it looks impossible. Crouch and walk in to corner clip through.
# The normal route is up onto the little platform, then over the top.
slab = pygame.Rect(920, 290, 160, 136)

# Glitch 2: a tall wall with a weak spot. Dash into it from the platform at its base
# to phase through. The normal route is a staircase of platforms up and over.
phase_wall = pygame.Rect(1500, 170, 24, 310)

solids = [
    pygame.Rect(0, HEIGHT - 60, WORLD_W, 60),  # floor

    # Intro: a block to jump over and a platform to practice jump height
    pygame.Rect(300, 420, 40, 60),
    pygame.Rect(480, 390, 100, 20),

    # Squeeze section
    pygame.Rect(790, 390, 80, 20),             # step up to the slab's top
    slab,

    # Phase wall section (staircase = the slow way)
    pygame.Rect(1400, 390, 80, 20),            # R1: also the dash launch pad
    pygame.Rect(1300, 310, 80, 20),            # R2
    pygame.Rect(1400, 230, 80, 20),            # R3
    phase_wall,

    # Run to the finish
    pygame.Rect(1800, 420, 40, 60),
    pygame.Rect(2000, 390, 40, 90),

    pygame.Rect(-20, 0, 20, HEIGHT),           # invisible left wall
    pygame.Rect(WORLD_W, 0, 20, HEIGHT),       # invisible right wall
]
goal = pygame.Rect(2300, 380, 30, 100)

clip_blocks = [slab]                           # solids that allow the corner clip
phase_walls = [(phase_wall, 340, 400)]         # (wall, weak spot top, weak spot bottom)


def phase_band(solid):
    """Return (top, bottom) of the weak spot if this solid is a phase wall, else None."""
    for wall, band_top, band_bottom in phase_walls:
        if wall is solid:
            return band_top, band_bottom
    return None


def draw_text(text, x, y, color=(240, 240, 240)):
    screen.blit(font.render(text, True, color), (x, y))


def draw_avatar(body, facing, vel_x, vel_y, on_ground, crouching, dashing,
                glitch_timer, squash, tick):
    """Draw the little glitch bot. `body` is the player's hitbox, already shifted for the camera."""
    # 1. Squash and stretch: pick how wide and tall to draw the body this frame
    sx, sy = 1.0, 1.0
    if dashing:
        sx, sy = 1.3, 0.8                      # stretched out flat
    elif squash > 0:
        sx, sy = 1 + squash * 0.8, 1 - squash  # squished from landing
    elif not on_ground:
        stretch = min(abs(vel_y) / MAX_FALL, 1) * 0.15
        sx, sy = 1 - stretch * 0.6, 1 + stretch  # a little taller when moving fast vertically
    elif crouching:
        sx, sy = 1.15, 0.7                     # ducked

    width = int(body.width * sx)
    height = int(body.height * sy)
    # Anchor to the feet so the avatar never sinks into the floor
    rect = pygame.Rect(body.centerx - width // 2, body.bottom - height, width, height)

    # 2. Body color for the current state
    if dashing:
        color = DASH_COLOR
    elif crouching:
        color = CROUCH_COLOR
    else:
        color = BODY_COLOR

    # 3. Dash trail: a few darker copies behind you
    if dashing:
        for i in (3, 2, 1):
            trail = rect.move(-facing * 14 * i, 0)
            pygame.draw.rect(screen, (200 - i * 30, 170 - i * 25, 90), trail, border_radius=10)

    # 4. The body: normally one rounded block, but sliced and shifted while glitching
    if glitch_timer > 0:
        slices = 6
        slice_h = height / slices
        for i in range(slices):
            top = rect.y + round(i * slice_h)
            bottom = rect.y + round((i + 1) * slice_h)
            piece = pygame.Rect(rect.x + random.randint(-10, 10), top, width, bottom - top)
            pygame.draw.rect(screen, GLITCH_COLORS[i % 2] if i % 3 else color, piece)
    else:
        pygame.draw.rect(screen, color, rect, border_radius=10)

    # 5. Antenna that sways opposite to your movement
    base = (rect.centerx, rect.y)
    tip = (rect.centerx - int(vel_x * 1.5), rect.y - 14)
    pygame.draw.line(screen, color, base, tip, 3)
    pygame.draw.circle(screen, (255, 90, 120), tip, 4)

    # 6. Eyes: they look where you're facing, and up or down with your vertical speed
    eye_y = rect.y + int(height * 0.3)
    look_y = max(-2, min(2, int(vel_y * 0.3)))
    blinking = tick % 200 < 6
    for side in (-1, 1):
        eye_x = rect.centerx + side * int(width * 0.22) + facing * int(width * 0.06)
        if blinking:
            pygame.draw.line(screen, (20, 20, 30), (eye_x - 5, eye_y), (eye_x + 5, eye_y), 2)
        else:
            pygame.draw.circle(screen, (255, 255, 255), (eye_x, eye_y), 6)
            pygame.draw.circle(screen, (20, 20, 30), (eye_x + facing * 2, eye_y + look_y), 3)


best_frames = None  # best finish time so far, counted in frames
restart = True      # the first pass through the loop sets up a fresh run
tick = 0            # counts frames forever (used for blinking)

running = True
while running:
    # 0. Start (or restart) a run
    if restart:
        player = pygame.Rect(40, 300, 40, 60)  # x, y, width, height
        pos_x = float(player.x)  # exact positions (Rects only hold whole numbers)
        pos_y = float(player.y)
        vel_x = 0.0
        vel_y = 0.0
        on_ground = False
        facing = 1          # 1 = right, -1 = left
        coyote_timer = 0    # frames of "grace" left to jump after leaving a ledge
        jump_buffer = 0     # frames a jump press is remembered
        glitch_timer = 0    # frames left on the glitch flicker effect
        squash = 0.0        # landing squish (drawing only)
        was_on_ground = False
        dash_timer = 0      # frames left in the current dash
        dash_cooldown = 0   # frames until you can dash again
        run_frames = 0      # the speedrun timer, counted in frames
        started = False
        finished = False
        restart = False

    # 1. Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r:
                restart = True
            else:
                started = True  # the timer starts on your first input
                if event.key in JUMP_KEYS:
                    jump_buffer = JUMP_BUFFER
                elif event.key in DASH_KEYS and dash_cooldown == 0:
                    dash_timer = DASH_FRAMES
                    dash_cooldown = DASH_COOLDOWN

    # Jump if a press is remembered and you have ground (or coyote time) under you
    if jump_buffer > 0 and coyote_timer > 0:
        vel_y = JUMP_STRENGTH
        coyote_timer = 0  # use up the grace period so you can't jump twice
        jump_buffer = 0
        dash_timer = 0    # jumping cancels a dash
    if jump_buffer > 0:
        jump_buffer -= 1

    # 2. Update the game
    keys = pygame.key.get_pressed()
    crouching = any(keys[k] for k in CROUCH_KEYS)
    jump_held = any(keys[k] for k in JUMP_KEYS)
    dashing = dash_timer > 0
    if dash_cooldown > 0:
        dash_cooldown -= 1

    # --- Horizontal movement ---
    move = 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        move -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        move += 1
    if move != 0:
        facing = move
        started = True

    if dashing:
        vel_x = facing * DASH_SPEED
        dash_timer -= 1
    else:
        accel = ACCEL if on_ground else AIR_ACCEL
        friction = FRICTION if on_ground else AIR_FRICTION
        if move != 0:
            if on_ground and vel_x * move < 0:
                accel = TURN_ACCEL  # snap around when reversing on the ground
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
            band = phase_band(solid)

            if crouching and solid in clip_blocks and sliver <= CLIP_WINDOW:
                # CORNER CLIP: slip through to the other side, keep your speed
                if vel_x > 0:
                    player.left = solid.right
                elif vel_x < 0:
                    player.right = solid.left
                glitch_timer = GLITCH_FRAMES
            elif dashing and band is not None and band[0] <= player.centery <= band[1]:
                # WALL PHASE: dashing into the weak spot passes you through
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
                dash_timer = 0  # hitting a wall ends the dash
            pos_x = float(player.x)

    # When a dash runs out, don't keep dash speed
    if dashing and dash_timer == 0:
        vel_x = max(-MAX_SPEED, min(MAX_SPEED, vel_x))

    # --- Vertical movement ---
    if dashing:
        vel_y = 0  # hover while dashing
    else:
        gravity = GRAVITY
        if vel_y < 0 and not jump_held:
            gravity = GRAVITY * JUMP_CUT   # let go early = shorter jump
        elif vel_y > 0:
            gravity = GRAVITY * FALL_MULT  # falling is heavier than rising
        vel_y = min(vel_y + gravity, MAX_FALL)

    pos_y += vel_y
    player.y = round(pos_y)

    was_on_ground = on_ground
    landing_speed = vel_y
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

    # --- Landing squash (drawing only): bigger squish for harder landings ---
    if on_ground and not was_on_ground and landing_speed > 2:
        squash = min(0.35, 0.1 + landing_speed / MAX_FALL * 0.25)
    squash = max(0.0, squash - 0.04)

    # --- Coyote time: refill while grounded, tick down once airborne ---
    if on_ground:
        coyote_timer = COYOTE_FRAMES
    else:
        coyote_timer = max(0, coyote_timer - 1)

    # --- Goal and timer ---
    if not finished and player.colliderect(goal):
        finished = True
        if best_frames is None or run_frames < best_frames:
            best_frames = run_frames
    if started and not finished:
        run_frames += 1

    # --- Camera: follow the player, but stay inside the level ---
    camera_x = max(0, min(WORLD_W - WIDTH, player.centerx - WIDTH // 2))

    # 3. Draw everything (everything in the world is shifted left by camera_x)
    screen.fill((20, 20, 30))
    for solid in solids:
        pygame.draw.rect(screen, (70, 70, 90), solid.move(-camera_x, 0))
    pygame.draw.rect(screen, (240, 200, 60), goal.move(-camera_x, 0))
    if DEBUG:
        for block in clip_blocks:
            pygame.draw.rect(screen, (160, 60, 200), block.move(-camera_x, 0), 2)
        for wall, band_top, band_bottom in phase_walls:
            weak_spot = pygame.Rect(wall.x, band_top, wall.width, band_bottom - band_top)
            pygame.draw.rect(screen, (60, 200, 200), weak_spot.move(-camera_x, 0), 2)

    body = player.move(-camera_x, 0)
    draw_avatar(body, facing, vel_x, vel_y, on_ground, crouching, dashing,
                glitch_timer, squash, tick)
    if glitch_timer > 0:
        glitch_timer -= 1
    if DEBUG:
        pygame.draw.rect(screen, (255, 255, 255), body, 1)  # the real hitbox
    tick += 1

    # HUD
    draw_text(f"{run_frames / FPS:.2f}", 20, 16)
    if best_frames is not None:
        draw_text(f"Best {best_frames / FPS:.2f}", 20, 48, (240, 200, 60))
    if finished:
        draw_text("FINISH!  Press R to run it again", 300, 240, (240, 200, 60))
    pygame.display.flip()

    # 4. Lock the game to 60 frames per second
    clock.tick(FPS)

pygame.quit()