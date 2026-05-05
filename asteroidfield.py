# =====================================================================
# asteroidfield.py — invisible "spawner" that creates new asteroids.
#
# It is a Sprite (so it can live in the `updatable` group and get its
# update() called every frame), but it has no draw() override — the
# spawner itself never appears on screen. Its only job is: every
# ASTEROID_SPAWN_RATE_SECONDS, pick a screen edge and launch a new
# asteroid inward at a random angle and speed.
# =====================================================================

import pygame
import random
from asteroid import Asteroid
# `import *` pulls in every constant (SCREEN_WIDTH, ASTEROID_KINDS, etc.)
# Convenient here because we use a lot of them.
from constants import *


class AsteroidField(pygame.sprite.Sprite):
    # `edges` is a class-level table describing the four screen sides.
    # Each entry is a pair: [direction_vector, position_function].
    #   direction_vector -> which way an asteroid spawned on this edge
    #                       should move (toward the screen interior).
    #   position_function(t) -> given t in [0, 1], returns a point on
    #                           that edge (just outside the screen so
    #                           the asteroid drifts INTO view).
    edges = [
        # Left edge: spawn off the left, push to the right (+x).
        [
            pygame.Vector2(1, 0),
            lambda y: pygame.Vector2(-ASTEROID_MAX_RADIUS, y * SCREEN_HEIGHT),
        ],
        # Right edge: spawn off the right, push to the left (-x).
        [
            pygame.Vector2(-1, 0),
            lambda y: pygame.Vector2(
                SCREEN_WIDTH + ASTEROID_MAX_RADIUS, y * SCREEN_HEIGHT
            ),
        ],
        # Top edge: spawn above, push down (+y, since y grows downward).
        [
            pygame.Vector2(0, 1),
            lambda x: pygame.Vector2(x * SCREEN_WIDTH, -ASTEROID_MAX_RADIUS),
        ],
        # Bottom edge: spawn below, push up (-y).
        [
            pygame.Vector2(0, -1),
            lambda x: pygame.Vector2(
                x * SCREEN_WIDTH, SCREEN_HEIGHT + ASTEROID_MAX_RADIUS
            ),
        ],
    ]

    def __init__(self):
        # Register self into self.containers (set by main.py).
        # Calling Sprite.__init__ explicitly so we don't go through
        # CircleShape's constructor (this object has no position).
        pygame.sprite.Sprite.__init__(self, self.containers)
        # Counts seconds since the last spawn; reset to 0 after spawning.
        self.spawn_timer = 0.0

    # Helper: actually create an Asteroid at the requested spot/velocity.
    # Note we don't keep the returned object — it's automatically added
    # to the asteroids/updatable/drawable groups via Asteroid.containers.
    def spawn(self, radius, position, velocity):
        asteroid = Asteroid(position.x, position.y, radius)
        asteroid.velocity = velocity

    # Called every frame by the updatable group.
    def update(self, dt):
        # Add the elapsed time to our timer.
        self.spawn_timer += dt
        # If enough time passed, spawn a new asteroid and reset timer.
        if self.spawn_timer > ASTEROID_SPAWN_RATE_SECONDS:
            self.spawn_timer = 0

            # Pick one of the four edges at random.
            edge = random.choice(self.edges)
            # Pick a random forward speed.
            speed = random.randint(40, 100)
            # Velocity = edge's inward direction * speed.
            velocity = edge[0] * speed
            # Add up to ±30° of jitter so asteroids don't all fly the
            # exact same direction off an edge.
            velocity = velocity.rotate(random.randint(-30, 30))
            # Pick a random point along that edge (t in [0, 1]).
            position = edge[1](random.uniform(0, 1))
            # Random size tier 1..ASTEROID_KINDS (small / medium / large).
            kind = random.randint(1, ASTEROID_KINDS)
            # Spawn it: radius scales with the size tier.
            self.spawn(ASTEROID_MIN_RADIUS * kind, position, velocity)
