# =====================================================================
# asteroid.py — one rock floating across the screen.
#
# Inherits from CircleShape so it already has position/velocity/radius
# and is auto-added to the sprite groups listed in Asteroid.containers
# (asteroids + updatable + drawable — see main.py).
# =====================================================================

import random

import pygame
from constants import LINE_WIDTH, ASTEROID_MIN_RADIUS
from circleshape import CircleShape
from logger import log_event


class Asteroid(CircleShape):
    def __init__(self, x, y, radius):
        # Just hand off to CircleShape — all the setup lives there.
        super().__init__(x, y, radius)

    # Draw an unfilled white circle (LINE_WIDTH outline).
    # Called every frame by the drawable group via main.py's draw loop.
    def draw(self, screen):
        pygame.draw.circle(screen,(255, 255, 255), self.position, self.radius, LINE_WIDTH)

    # Move this asteroid in a straight line. Called each frame by the
    # updatable group. dt scales the step so motion is frame-rate-independent.
    def update(self, dt):
        self.position += self.velocity * dt

    # Called when this asteroid is hit by a bullet.
    # Removes itself, and — if it was big enough — spawns two smaller,
    # faster children flying in spread directions.
    def split(self):
        self.kill()  # remove this asteroid from all groups (disappears)

        # Smallest tier: nothing left to split into. Just disappear.
        if self.radius <= ASTEROID_MIN_RADIUS:
            return
        log_event("asteroid_split")
        # Pick a spread angle. Using the same magnitude for both children
        # (one +angle, one -angle) makes them fly apart symmetrically
        # relative to the parent's original heading.
        angle = random.uniform(0, 360)  # random angle in degrees
        movement_1 = self.velocity.rotate(angle)   # parent's velocity rotated by +angle
        movement_2 = self.velocity.rotate(-angle)  # same magnitude, opposite rotation

		# Children are one tier smaller than the parent.
        new_radius = self.radius - ASTEROID_MIN_RADIUS

		# Spawn the two children at the parent's current position.
		# Because Asteroid.containers includes `drawable`, these new
		# objects are AUTOMATICALLY added to the drawable group inside
		# CircleShape.__init__, so main.py's draw loop will render them
		# next frame. We don't have to call draw() ourselves.
        asteroid_1 = Asteroid(self.position.x, self.position.y, new_radius)
        asteroid_2 = Asteroid(self.position.x, self.position.y, new_radius)

		# Children move 20% faster than the parent's speed (1.2x scale).
        asteroid_1.velocity = movement_1 * 1.2
        asteroid_2.velocity = movement_2 * 1.2

