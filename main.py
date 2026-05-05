# =====================================================================
# main.py — entry point of the Asteroids game.
#
# Big picture for beginners:
#   A pygame game runs a "game loop" — an infinite loop that, on every
#   iteration (called a "frame"), does 4 things:
#       1. Read input (keyboard, mouse, window-close event)
#       2. Update game state (move things, run physics, spawn enemies)
#       3. Draw everything onto a hidden image (the "back buffer")
#       4. Show that image on screen ("flip" the buffers)
#   The loop runs ~60 times per second so motion looks smooth.
# =====================================================================

# sys: standard-library module. Used here for sys.exit() to cleanly
# terminate the program when the player dies.
import sys

# pygame: the game engine library (window, drawing, input, sound, etc.)
import pygame
# logger helpers (defined in logger.py):
#   log_event(name) -> record a one-off event (e.g. "asteroid_shot")
#   log_state()     -> print per-frame debug info to stdout
from logger import log_event, log_state
# Pull in tunable numbers (resolution, speeds, sizes) from constants.py
from constants import SCREEN_WIDTH, SCREEN_HEIGHT
# Player class — the triangle ship the user controls
from player import Player
# AsteroidField — invisible spawner that periodically creates new asteroids
from asteroidfield import AsteroidField
# Asteroid — one rock floating around the screen
from asteroid import Asteroid
# Shot — one bullet fired by the player
from shot import Shot


# main() — runs when this file is executed directly (see bottom of file).
def main():
    # Print pygame version + screen size so launch info is visible in terminal.
    print(f"Starting Asteroids with pygame version: {pygame.version.ver}")
    print(f"Screen width: {SCREEN_WIDTH}, Screen height: {SCREEN_HEIGHT}")

    # pygame.init() turns on every pygame subsystem (video, audio, input).
    # Must be called before using any other pygame feature.
    pygame.init()

    # Open the actual game window. `set_mode` returns a Surface — the canvas
    # we draw the whole frame onto. SCREEN_WIDTH x SCREEN_HEIGHT pixels.
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    # Clock object: caps the loop's speed and reports how much time passed
    # between frames (used for smooth, frame-rate-independent motion).
    clock = pygame.time.Clock()

    # dt = "delta time" — fraction of a second elapsed since previous frame.
    # Starts at 0 because no previous frame exists on the first iteration.
    dt = 0

    # ------------------------------------------------------------------
    # SPRITE GROUPS — what they are and why we need them.
    #
    # In pygame, every visible/movable thing (player, asteroid, bullet) is a
    # "sprite". A sprite Group is just a container — like a Python list, but
    # with two superpowers:
    #   * Group.update(dt) -> calls .update(dt) on every sprite inside.
    #   * iterating + draw -> draws all of them.
    #
    # Instead of keeping a separate variable for each asteroid and remembering
    # to update + draw each one by hand, we put them in groups and process
    # the whole group in one line. A single sprite can live in multiple
    # groups at the same time — that's how we get different "views" of
    # the same objects:
    #
    #   updatable -> every sprite that needs its update() called each frame
    #                (movement, input, timers). Player + Asteroids + AsteroidField.
    #
    #   drawable  -> every sprite that needs to render to the screen.
    #                Player + Asteroids. (AsteroidField is invisible,
    #                so it is NOT in this group.)
    #
    #   asteroids -> ONLY the asteroids. Useful later for collision checks
    #                ("does the player or a bullet hit any asteroid?")
    #                because we can scan just the rocks instead of every sprite.
    # ------------------------------------------------------------------
    updatable = pygame.sprite.Group()  # everything that ticks each frame
    drawable = pygame.sprite.Group()   # everything that renders each frame
    asteroids = pygame.sprite.Group()  # only asteroids (for collision scans)
    shots = pygame.sprite.Group()      # only bullets (for collision scans)

    # `containers` is a class attribute read by the CircleShape base class
    # in its __init__. When a Player/Asteroid/AsteroidField is created,
    # CircleShape automatically registers it into every group listed here.
    # That means we never have to call `updatable.add(player)` manually.
    Player.containers = (updatable, drawable)              # ship: updates + draws
    Asteroid.containers = (asteroids, updatable, drawable) # rocks: tracked, update, draw
    AsteroidField.containers = (updatable)                 # spawner: only needs update tick
    Shot.containers = (shots, updatable, drawable)         # bullets: tracked, update, draw

    # Create the player at the middle of the screen.
    # `//` is integer division (drops decimals).
    # We don't keep the returned object in a local variable because the
    # sprite groups already hold a reference — pygame will keep it alive.
    player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    # Create the asteroid spawner. Same idea — group keeps the reference.
    AsteroidField()

    # ============================================================
    # MAIN GAME LOOP — runs forever until the window is closed.
    # ============================================================
    while True:
        # Print per-frame debug info to stdout (helpful while learning).
        log_state()

        # Handle OS events (mouse clicks, key presses queued by the OS,
        # window close button). pygame.event.get() drains the event queue.
        for event in pygame.event.get():
            # If user clicked the window's X button -> exit main() cleanly.
            if event.type == pygame.QUIT:
                return

        # Wipe the screen to solid black before drawing the new frame.
        # Without this, every frame would draw on top of the previous one
        # and we'd see motion trails everywhere.
        screen.fill((0, 0, 0))

        # Loop over every sprite registered in `drawable` and ask it to draw
        # itself onto our screen surface. Each sprite knows its own shape.
        for draw in drawable:
            draw.draw(screen)

        # pygame uses double buffering: we drew everything onto a hidden
        # "back buffer". flip() swaps it with the visible screen so the
        # player sees the new frame all at once (no flicker).
        pygame.display.flip()


        # clock.tick(60): pause just long enough so the loop runs at most
        # 60 times per second. It returns the milliseconds since the last
        # tick. Dividing by 10.0 converts to a "tenths-of-a-second" unit
        # this game uses to scale movement so speed feels consistent
        # even when the frame rate dips.
        dt = clock.tick(60) / 1000.0


        # Tell every updatable sprite "another `dt` of time passed — react".
        # Player reads keys and moves; AsteroidField counts its spawn timer;
        # each Asteroid moves along its velocity vector.
        updatable.update(dt)

        # ----------------------------------------------------------
        # COLLISION CHECKS — run AFTER everything has moved this frame.
        # For every asteroid:
        #   1. Test it against every active bullet. On a hit, split the
        #      asteroid (spawns 2 children if big enough, else removes
        #      itself) and kill the bullet. Break out so this same
        #      asteroid doesn't get tested against more shots after it
        #      already died.
        #   2. Test it against the player. On a hit, log it and exit.
        # ----------------------------------------------------------
        for asteroid in asteroids:
            for shot in shots:
                if asteroid.collides_with(shot):
                    log_event("asteroid_shot")
                    asteroid.split()  # remove + maybe spawn children
                    shot.kill()       # remove bullet from all groups
                    break             # this asteroid is gone, skip rest
            if asteroid.collides_with(player):
                log_event("player_hit")
                print("Game over!")
                sys.exit()  # hard quit — bypass main()'s clean return



# Standard Python idiom: only run main() when this file is executed
# directly (e.g. `python main.py`). If another file imports this one,
# main() will NOT run automatically — handy for tests/tools.
if __name__ == "__main__":
    main()
