from __future__ import annotations

import random
from dataclasses import dataclass

from .models import Cell, Difficulty
from .pathfinding import count_simple_paths, shortest_path


Edge = frozenset[Cell]


@dataclass(frozen=True)
class Maze:
    size: int
    edges: frozenset[Edge]

    @property
    def start(self) -> Cell:
        return Cell(0, 0)

    @property
    def goal(self) -> Cell:
        return Cell(self.size - 1, self.size - 1)

    def contains(self, cell: Cell) -> bool:
        return 0 <= cell.row < self.size and 0 <= cell.col < self.size

    def neighbors(self, cell: Cell) -> tuple[Cell, ...]:
        candidates = (
            Cell(cell.row - 1, cell.col),
            Cell(cell.row + 1, cell.col),
            Cell(cell.row, cell.col - 1),
            Cell(cell.row, cell.col + 1),
        )
        return tuple(
            candidate
            for candidate in candidates
            if self.contains(candidate) and _edge(cell, candidate) in self.edges
        )

    def can_move(self, source: Cell, destination: Cell) -> bool:
        return self.contains(destination) and _edge(source, destination) in self.edges

    def has_wall_between(self, source: Cell, destination: Cell) -> bool:
        return _edge(source, destination) not in self.edges


class MazeGenerator:
    def __init__(self, retries: int = 100) -> None:
        self._retries = retries

    def generate(self, difficulty: Difficulty, seed: int | None = None) -> Maze:
        rng = random.Random(seed)
        target_paths = difficulty.possible_paths

        for _ in range(max(1, self._retries)):
            maze = self._generate_perfect_maze(difficulty.size, rng)
            if target_paths == 1:
                return maze

            maze = self._add_routes_until_target(maze, target_paths, rng)
            if count_simple_paths(maze, limit=target_paths + 1) == target_paths:
                return maze

        raise RuntimeError(f"could not generate {difficulty.name} maze with {target_paths} paths")

    def _generate_perfect_maze(self, size: int, rng: random.Random) -> Maze:
        start = Cell(0, 0)
        stack = [start]
        visited = {start}
        edges: set[Edge] = set()

        while stack:
            current = stack[-1]
            unvisited = [
                neighbor
                for neighbor in _grid_neighbors(current, size)
                if neighbor not in visited
            ]

            if not unvisited:
                stack.pop()
                continue

            next_cell = rng.choice(unvisited)
            edges.add(_edge(current, next_cell))
            visited.add(next_cell)
            stack.append(next_cell)

        return Maze(size=size, edges=frozenset(edges))

    def _add_routes_until_target(self, maze: Maze, target_paths: int, rng: random.Random) -> Maze:
        result = self._search_exact_route_additions(maze, target_paths, rng)
        if result is not None:
            return result

        edges = set(maze.edges)
        candidates = [
            _edge(cell, neighbor)
            for cell in _all_cells(maze.size)
            for neighbor in _grid_neighbors(cell, maze.size)
            if cell < neighbor and _edge(cell, neighbor) not in edges
        ]
        rng.shuffle(candidates)

        for candidate in candidates:
            trial_edges = frozenset((*edges, candidate))
            trial = Maze(size=maze.size, edges=trial_edges)
            path_count = count_simple_paths(trial, limit=target_paths + 1)
            if path_count <= target_paths:
                edges.add(candidate)
            if path_count == target_paths:
                return Maze(size=maze.size, edges=frozenset(edges))

        return Maze(size=maze.size, edges=frozenset(edges))

    def _search_exact_route_additions(
        self,
        maze: Maze,
        target_paths: int,
        rng: random.Random,
    ) -> Maze | None:
        base_edges = set(maze.edges)
        candidates = [
            _edge(cell, neighbor)
            for cell in _all_cells(maze.size)
            for neighbor in _grid_neighbors(cell, maze.size)
            if cell < neighbor and _edge(cell, neighbor) not in base_edges
        ]
        rng.shuffle(candidates)

        def search(edges: set[Edge], start_index: int, current_count: int) -> Maze | None:
            if current_count == target_paths:
                return Maze(size=maze.size, edges=frozenset(edges))

            for index in range(start_index, len(candidates)):
                candidate = candidates[index]
                if candidate in edges:
                    continue
                trial_edges = set(edges)
                trial_edges.add(candidate)
                trial = Maze(size=maze.size, edges=frozenset(trial_edges))
                path_count = count_simple_paths(trial, limit=target_paths + 1)
                if current_count < path_count <= target_paths:
                    result = search(trial_edges, index + 1, path_count)
                    if result is not None:
                        return result
            return None

        return search(base_edges, 0, count_simple_paths(maze, limit=target_paths + 1))


def validate_maze(maze: Maze) -> None:
    shortest_path(maze)


def _edge(a: Cell, b: Cell) -> Edge:
    return frozenset((a, b))


def _grid_neighbors(cell: Cell, size: int) -> tuple[Cell, ...]:
    candidates = (
        Cell(cell.row - 1, cell.col),
        Cell(cell.row + 1, cell.col),
        Cell(cell.row, cell.col - 1),
        Cell(cell.row, cell.col + 1),
    )
    return tuple(candidate for candidate in candidates if 0 <= candidate.row < size and 0 <= candidate.col < size)


def _all_cells(size: int) -> tuple[Cell, ...]:
    return tuple(Cell(row, col) for row in range(size) for col in range(size))
