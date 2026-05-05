# =====================================================================
# shot.py — a single bullet fired by the player.
#
# Inherits from CircleShape so it already has position / velocity /
# radius and is auto-added to the sprite groups listed in
# Shot.containers (shots + updatable + drawable — see main.py).
# Player.shoot() creates one of these and sets its velocity.
# =====================================================================

import pygame

from circleshape import CircleShape
from constants import SHOT_RADIUS, LINE_WIDTH

class Shot(CircleShape):
    def __init__(self, x, y):
        # Hand off to CircleShape — sets position, zero velocity, radius,
        # and registers this sprite into Shot.containers.
        # The actual flight velocity is set by Player.shoot() right after.
        super().__init__(x, y, SHOT_RADIUS)

    # Draw an unfilled white circle (LINE_WIDTH outline).
    # Called every frame by the drawable group via main.py's draw loop.
    def draw(self, screen):
        pygame.draw.circle(screen,(255, 255, 255), self.position, self.radius, LINE_WIDTH)

    # Move the bullet in a straight line. Called each frame by the
    # updatable group. dt scales the step so motion is frame-rate-independent.
    # Note: shots are never removed when they leave the screen — they fly
    # forever until they collide with an asteroid (see main.py collision loop).
    def update(self, dt):
        self.position += self.velocity * dt
