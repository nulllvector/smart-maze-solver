from __future__ import annotations

from collections import deque

from .models import Cell


class NoPathError(ValueError):
    """Raised when a maze has no path from start to goal."""


def shortest_path(maze: "Maze", start: Cell | None = None, goal: Cell | None = None) -> list[Cell]:
    start = start or maze.start
    goal = goal or maze.goal
    parents: dict[Cell, Cell | None] = {start: None}
    queue: deque[Cell] = deque([start])

    while queue:
        current = queue.popleft()
        if current == goal:
            return _reconstruct_path(parents, goal)
        for neighbor in maze.neighbors(current):
            if neighbor not in parents:
                parents[neighbor] = current
                queue.append(neighbor)

    raise NoPathError("maze does not contain a path from start to goal")


def count_simple_paths(
    maze: "Maze",
    start: Cell | None = None,
    goal: Cell | None = None,
    limit: int | None = None,
) -> int:
    start = start or maze.start
    goal = goal or maze.goal
    found = 0
    visited = {start}

    def visit(cell: Cell) -> None:
        nonlocal found
        if limit is not None and found >= limit:
            return
        if cell == goal:
            found += 1
            return

        for neighbor in maze.neighbors(cell):
            if neighbor in visited:
                continue
            visited.add(neighbor)
            visit(neighbor)
            visited.remove(neighbor)

    visit(start)
    return found


def _reconstruct_path(parents: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    path: list[Cell] = []
    current: Cell | None = goal
    while current is not None:
        path.append(current)
        current = parents[current]
    path.reverse()
    return path


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .maze import Maze
