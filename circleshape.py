# =====================================================================
# circleshape.py — shared base class for every round game object.
#
# Why a base class?
#   Player and Asteroid both have:
#     * a position on screen
#     * a velocity (direction + speed)
#     * a collision radius (treat them as circles for hit-testing)
#   Instead of repeating that code in every class, we put it once HERE
#   and the other classes "inherit" from CircleShape with the syntax:
#       class Player(CircleShape):
#   Player then automatically gets all CircleShape's attributes/methods.
# =====================================================================

import pygame


# We inherit from pygame.sprite.Sprite so pygame knows how to manage us
# inside Groups (see the SPRITE GROUPS comment in main.py).
class CircleShape(pygame.sprite.Sprite):
    def __init__(self, x, y, radius):
        # `containers` is set by main.py before any object is created
        # (e.g. Player.containers = (updatable, drawable)).
        # If it exists, pass it to Sprite.__init__ so pygame auto-adds
        # this new instance to those groups. If not, just init normally.
        if hasattr(self, "containers"):
            super().__init__(self.containers)
        else:
            super().__init__()

        # Vector2 is a 2D point (x, y). Used for both position and velocity
        # because pygame gives us math operators (+, *, .rotate(), etc.)
        # that make movement code clean.
        self.position = pygame.Vector2(x, y)   # where the object is
        self.velocity = pygame.Vector2(0, 0)   # how it's moving (px per dt)
        self.radius = radius                   # used for drawing + collision

    # Subclasses (Player, Asteroid) MUST replace this with their own
    # drawing code. The base version does nothing.
    def draw(self, screen):
        pass

    # Subclasses MUST replace this too. Called every frame with dt
    # (time since last frame) so they can move/animate.
    def update(self, dt):
        pass

    # Circle-vs-circle hit test. Two circles overlap when the distance
    # between their centers is less than the sum of their radii.
    # Both Player and Asteroid inherit this — that's why every game
    # object is treated as a circle for collision purposes (even the
    # triangle-shaped player ship).
    def collides_with(self, other):
         return self.position.distance_to(other.position) < self.radius + other.radius
