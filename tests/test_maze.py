import unittest

from smart_maze_solver.config import DIFFICULTIES
from smart_maze_solver.maze import MazeGenerator, validate_maze
from smart_maze_solver.pathfinding import count_simple_paths, shortest_path


class MazeGeneratorTests(unittest.TestCase):
    def test_each_difficulty_generates_a_solvable_maze_with_expected_path_count(self):
        generator = MazeGenerator()

        for index, difficulty in enumerate(DIFFICULTIES):
            with self.subTest(difficulty=difficulty.name):
                maze = generator.generate(difficulty, seed=1200 + index)

                validate_maze(maze)
                self.assertEqual(difficulty.size, maze.size)
                self.assertEqual(
                    difficulty.possible_paths,
                    count_simple_paths(maze, limit=difficulty.possible_paths + 1),
                )

    def test_generator_fallback_preserves_exact_path_count(self):
        generator = MazeGenerator(retries=0)

        for difficulty in DIFFICULTIES:
            with self.subTest(difficulty=difficulty.name):
                maze = generator.generate(difficulty, seed=42)

                validate_maze(maze)
                self.assertEqual(
                    difficulty.possible_paths,
                    count_simple_paths(maze, limit=difficulty.possible_paths + 1),
                )

    def test_shortest_path_starts_and_ends_at_required_cells(self):
        maze = MazeGenerator().generate(DIFFICULTIES[0], seed=22)

        path = shortest_path(maze)

        self.assertEqual(maze.start, path[0])
        self.assertEqual(maze.goal, path[-1])
        self.assertTrue(all(maze.can_move(a, b) for a, b in zip(path, path[1:])))


if __name__ == "__main__":
    unittest.main()
