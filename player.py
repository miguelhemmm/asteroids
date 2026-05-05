# =====================================================================
# player.py — the user-controlled triangle ship.
#
# Inherits from CircleShape (see circleshape.py) so it already has:
#   self.position, self.velocity, self.radius, draw(), update().
# We override draw() and update() with player-specific behavior, and
# add a `rotation` attribute so the ship can face different directions.
# =====================================================================

import pygame
from circleshape import CircleShape
from constants import PLAYER_RADIUS, LINE_WIDTH, PLAYER_SHOOT_COOLDOWN_SECONDS, PLAYER_SHOT_SPEED, PLAYER_TURN_SPEED, PLAYER_SPEED
from shot import Shot


class Player(CircleShape):
	def __init__(self, x, y):
		# Run CircleShape's __init__ first (sets position/velocity/radius and
		# registers this sprite in the groups listed by Player.containers).
		super().__init__(x, y, PLAYER_RADIUS)
		# Heading in degrees. 0 = pointing up. Increases clockwise.
		self.rotation = 0
		self.shot_cooldown = 0.0  # seconds until we can shoot again (0 = ready)

	# Compute the three corners of the ship triangle based on current
	# position + rotation. Recomputed every frame because the ship rotates.
	def triangle(self):
		# `forward` = unit vector pointing where the nose looks.
		# Vector2(0, 1).rotate(angle) gives a direction vector for that angle.
		forward = pygame.Vector2(0, 1).rotate(self.rotation)
		# `right` = sideways vector, scaled to make the base of the triangle.
		# /1.5 makes the base narrower than the height (skinny ship).
		right = pygame.Vector2(0, 1).rotate(self.rotation + 90) * self.radius / 1.5
		# Three triangle corners: nose (a), back-left (b), back-right (c).
		a = self.position + forward * self.radius
		b = self.position - forward * self.radius - right
		c = self.position - forward * self.radius + right
		return [a, b, c]

	# Draw a white triangle outline using the corners from triangle().
	def draw(self, screen):
		pygame.draw.polygon(screen, (255, 255, 255), self.triangle(), LINE_WIDTH)

	# Spin the ship. Positive dt -> clockwise, negative -> counter-clockwise.
	def rotate(self, dt):
		self.rotation += PLAYER_TURN_SPEED * dt


	# Called every frame by the updatable group. Reads keyboard and acts.
	def update(self, dt):
		self.shot_cooldown = self.shot_cooldown - dt  # count down to 0
		# Snapshot of every key currently pressed (a dict-like object).
		keys = pygame.key.get_pressed()
		if keys[pygame.K_a]:    # A -> rotate left (negative dt = CCW)
			self.rotate(-dt)
		if keys[pygame.K_d]:    # D -> rotate right
			self.rotate(dt)
		if keys[pygame.K_w]:    # W -> move forward
			self.move(dt)
		if keys[pygame.K_s]:    # S -> move backward
			self.move(-dt)
		if keys[pygame.K_SPACE]: # SPACE -> shoot
			self.shoot()

	# Push the position along the current heading.
	def move(self, dt):
		# Start with "down" in pygame's coordinate system (y grows downward).
		unit_vector = pygame.Vector2(0, 1)
		# Rotate it to match where the ship is facing.
		rotated_vector = unit_vector.rotate(self.rotation)
		# Scale by speed and dt so movement is frame-rate-independent.
		rotated_with_speed_vector = rotated_vector * PLAYER_SPEED * dt
		# Add the offset to the current position to actually move.
		self.position += rotated_with_speed_vector

	# Fire one bullet from the ship's current position, traveling in the
	# direction the ship is facing. Rate-limited by self.shot_cooldown.
	def shoot(self):
		# Still cooling down from the last shot? Do nothing this frame.
		if self.shot_cooldown > 0:
			return
		# Reset the cooldown so the next shot can't fire until it elapses.
		self.shot_cooldown = PLAYER_SHOOT_COOLDOWN_SECONDS
		# Start with "down" in pygame's coordinate system (y grows downward).
		unit_vector = pygame.Vector2(0, 1)
		# Rotate it to match where the ship is facing.
		rotated_vector = unit_vector.rotate(self.rotation)
		# Scale by shot speed so the bullet moves faster than the ship.
		shot_velocity = rotated_vector * PLAYER_SHOT_SPEED
		# Spawn the bullet at the ship's center. We don't store it locally —
		# Shot.containers (set in main.py) auto-registers it into the
		# shots / updatable / drawable groups, which keep it alive.
		new_shot = Shot(self.position.x, self.position.y)
		# Apply the computed velocity so the new bullet starts moving.
		new_shot.velocity = shot_velocity
