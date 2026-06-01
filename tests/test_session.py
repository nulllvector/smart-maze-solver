import json
import tempfile
import unittest
from pathlib import Path

from smart_maze_solver.config import DIFFICULTIES
from smart_maze_solver.maze import MazeGenerator
from smart_maze_solver.models import Cell
from smart_maze_solver.pathfinding import shortest_path
from smart_maze_solver.session import PathStore, PathTracker, SolutionComparer


class PathTrackerTests(unittest.TestCase):
    def test_backtracked_cells_are_removed_from_visible_path(self):
        tracker = PathTracker()

        tracker.move_to(Cell(0, 1))
        tracker.move_to(Cell(0, 2))
        tracker.move_to(Cell(0, 1))

        self.assertEqual((Cell(0, 0), Cell(0, 1)), tracker.as_tuple())


class SolutionComparisonTests(unittest.TestCase):
    def test_comparison_reports_extra_steps_against_bfs_path(self):
        maze = MazeGenerator().generate(DIFFICULTIES[-1], seed=7)
        optimal = shortest_path(maze)
        comparison = SolutionComparer().compare(maze, tuple(optimal))

        self.assertTrue(comparison.is_optimal)
        self.assertEqual(0, comparison.extra_steps)


class PathStoreTests(unittest.TestCase):
    def test_save_writes_user_and_optimal_paths(self):
        maze = MazeGenerator().generate(DIFFICULTIES[-1], seed=8)
        comparison = SolutionComparer().compare(maze, tuple(shortest_path(maze)))

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "paths.json"
            PathStore(output).save(DIFFICULTIES[-1], comparison)

            saved = json.loads(output.read_text(encoding="utf-8"))

        self.assertEqual(1, len(saved))
        self.assertEqual("extreme", saved[0]["difficulty"])
        self.assertIn("user_path", saved[0])
        self.assertIn("optimal_path", saved[0])


if __name__ == "__main__":
    unittest.main()
