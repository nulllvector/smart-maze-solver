from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, order=True)
class Cell:
    row: int
    col: int

    def as_tuple(self) -> tuple[int, int]:
        return (self.row, self.col)


@dataclass(frozen=True)
class Difficulty:
    name: str
    size: int
    possible_paths: int


@dataclass(frozen=True)
class Comparison:
    user_path: tuple[Cell, ...]
    optimal_path: tuple[Cell, ...]

    @property
    def user_steps(self) -> int:
        return max(0, len(self.user_path) - 1)

    @property
    def optimal_steps(self) -> int:
        return max(0, len(self.optimal_path) - 1)

    @property
    def extra_steps(self) -> int:
        return self.user_steps - self.optimal_steps

    @property
    def is_optimal(self) -> bool:
        return self.extra_steps == 0


Path = Iterable[Cell]
