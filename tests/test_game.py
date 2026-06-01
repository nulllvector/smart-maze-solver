import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pygame

from smart_maze_solver.config import WINDOW_HEIGHT, WINDOW_WIDTH
from smart_maze_solver.game import COMPARISON_AUTO_ADVANCE_MS, SmartMazeGame
from smart_maze_solver.models import Cell, Comparison


class SmartMazeGameTests(unittest.TestCase):
    def tearDown(self):
        pygame.quit()

    def test_game_window_uses_configured_dimensions(self):
        game = SmartMazeGame()

        self.assertGreater(game.window_width, game.window_height)
        self.assertEqual(4 / 3, game.window_width / game.window_height)
        self.assertEqual(800, game.window_width)
        self.assertEqual(600, game.window_height)
        self.assertEqual(WINDOW_WIDTH, game.window_width)
        self.assertEqual(WINDOW_HEIGHT, game.window_height)
        self.assertEqual((WINDOW_WIDTH, WINDOW_HEIGHT), game.screen.get_size())

    def test_comparison_state_auto_advances_to_next_difficulty(self):
        game = SmartMazeGame()
        game.comparison = Comparison(
            user_path=(Cell(0, 0), Cell(0, 1)),
            optimal_path=(Cell(0, 0), Cell(0, 1)),
        )
        game.comparison_started_at = pygame.time.get_ticks() - COMPARISON_AUTO_ADVANCE_MS

        game._advance_after_comparison_delay()

        self.assertEqual(1, game.difficulty_index)
        self.assertIsNone(game.comparison)

    def test_final_comparison_state_ends_game_after_delay(self):
        game = SmartMazeGame()
        game.difficulty_index = 3
        game.comparison = Comparison(
            user_path=(Cell(0, 0), Cell(0, 1)),
            optimal_path=(Cell(0, 0), Cell(0, 1)),
        )
        game.comparison_started_at = pygame.time.get_ticks() - COMPARISON_AUTO_ADVANCE_MS

        should_continue = game._advance_after_comparison_delay()

        self.assertIs(False, should_continue)


if __name__ == "__main__":
    unittest.main()
