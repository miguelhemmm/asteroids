# =====================================================================
# constants.py — every "magic number" in the game lives here.
#
# Why a separate file?
#   Tweaking gameplay (faster ship? bigger asteroids?) means editing ONE
#   spot instead of hunting through code. Other files import what they
#   need with `from constants import ...`.
# =====================================================================

# Window size in pixels (width x height).
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

# Radius of the player's collision circle (also sizes the triangle ship).
PLAYER_RADIUS = 20

# Thickness of the lines used to draw shapes (player triangle, asteroids).
LINE_WIDTH = 2

# How fast the player rotates when A/D held — degrees per "tick" of dt.
PLAYER_TURN_SPEED = 300

# How fast the player moves forward/back when W/S held.
PLAYER_SPEED = 300

# Smallest asteroid radius. Bigger asteroids are multiples of this.
ASTEROID_MIN_RADIUS = 20

# Number of asteroid size tiers (1 = small, 2 = medium, 3 = large).
ASTEROID_KINDS = 3

# Wait this many seconds between asteroid spawns.
ASTEROID_SPAWN_RATE_SECONDS = 2

# Largest possible asteroid radius (= small * number of tiers).
# Used to spawn asteroids just off-screen so they appear to drift in.
ASTEROID_MAX_RADIUS = ASTEROID_MIN_RADIUS * ASTEROID_KINDS


# Radius of a bullet (also its collision circle).
SHOT_RADIUS = 5

# How fast a fired bullet travels (pixels per second).
# Should be noticeably larger than PLAYER_SPEED so shots leave the ship.
PLAYER_SHOT_SPEED = 500

# Minimum seconds between consecutive shots while SPACE is held.
# Prevents the player from spraying one shot per frame.
PLAYER_SHOOT_COOLDOWN_SECONDS = 0.3