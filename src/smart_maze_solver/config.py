from __future__ import annotations

from .models import Difficulty


DIFFICULTIES: tuple[Difficulty, ...] = (
    Difficulty("easy", 11, 4),
    Difficulty("medium", 15, 3),
    Difficulty("hard", 19, 2),
    Difficulty("extreme", 23, 1),
)

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
BOARD_PIXELS = 540
BOARD_MARGIN_X = 30
BOARD_MARGIN_Y = 30
WALL_THICKNESS = 6

BACKGROUND = (19, 24, 35)
BOARD_BACKGROUND = (235, 241, 247)
WALL_COLOR = (34, 40, 49)
USER_PATH_COLOR = (37, 99, 235)
FINAL_USER_PATH_COLOR = (249, 115, 22)
OPTIMAL_PATH_COLOR = (22, 163, 74)
HINT_COLOR = (168, 85, 247)
PLAYER_COLOR = (14, 165, 233)
START_COLOR = (16, 185, 129)
GOAL_COLOR = (244, 63, 94)
TEXT_COLOR = (239, 246, 255)
MUTED_TEXT_COLOR = (173, 184, 200)
