from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .models import Cell, Comparison, Difficulty
from .pathfinding import shortest_path


@dataclass
class PathTracker:
    path: list[Cell] = field(default_factory=lambda: [Cell(0, 0)])

    @property
    def current(self) -> Cell:
        return self.path[-1]

    def reset(self) -> None:
        self.path = [Cell(0, 0)]

    def move_to(self, cell: Cell) -> None:
        if len(self.path) >= 2 and self.path[-2] == cell:
            self.path.pop()
            return
        if cell != self.current:
            self.path.append(cell)

    def as_tuple(self) -> tuple[Cell, ...]:
        return tuple(self.path)


class SolutionComparer:
    def compare(self, maze: "Maze", user_path: tuple[Cell, ...]) -> Comparison:
        return Comparison(user_path=user_path, optimal_path=tuple(shortest_path(maze)))


class PathStore:
    def __init__(self, file_path: Path) -> None:
        self._file_path = file_path

    def save(self, difficulty: Difficulty, comparison: Comparison) -> None:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        entries = self._read_entries()
        entries.append(
            {
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "difficulty": difficulty.name,
                "grid_size": difficulty.size,
                "user_steps": comparison.user_steps,
                "optimal_steps": comparison.optimal_steps,
                "extra_steps": comparison.extra_steps,
                "user_path": [cell.as_tuple() for cell in comparison.user_path],
                "optimal_path": [cell.as_tuple() for cell in comparison.optimal_path],
            }
        )
        self._file_path.write_text(json.dumps(entries, indent=2), encoding="utf-8")

    def _read_entries(self) -> list[dict]:
        if not self._file_path.exists():
            return []
        return json.loads(self._file_path.read_text(encoding="utf-8"))


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .maze import Maze
