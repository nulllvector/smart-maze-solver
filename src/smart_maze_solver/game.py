from __future__ import annotations

from pathlib import Path

import pygame

from .config import (
    BACKGROUND,
    BOARD_BACKGROUND,
    BOARD_MARGIN_X,
    BOARD_MARGIN_Y,
    BOARD_PIXELS,
    DIFFICULTIES,
    FINAL_USER_PATH_COLOR,
    GOAL_COLOR,
    HINT_COLOR,
    MUTED_TEXT_COLOR,
    OPTIMAL_PATH_COLOR,
    PLAYER_COLOR,
    START_COLOR,
    TEXT_COLOR,
    USER_PATH_COLOR,
    WALL_COLOR,
    WALL_THICKNESS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from .maze import Maze, MazeGenerator
from .models import Cell, Comparison, Difficulty
from .pathfinding import shortest_path
from .session import PathStore, PathTracker, SolutionComparer


SIDE_PANEL_GAP = 30
COMPARISON_AUTO_ADVANCE_MS = 2500


class SmartMazeGame:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Smart Maze Solver")
        self._fit_layout_to_display()
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont("segoeui", 24, bold=True)
        self.body_font = pygame.font.SysFont("segoeui", 17)
        self.small_font = pygame.font.SysFont("segoeui", 14)
        self.generator = MazeGenerator()
        self.comparer = SolutionComparer()
        self.store = PathStore(Path("saved_paths") / "session_paths.json")
        self.difficulty_index = 0
        self.hint_cell: Cell | None = None
        self.comparison: Comparison | None = None
        self.comparison_started_at: int | None = None
        self._load_level()

    @property
    def difficulty(self) -> Difficulty:
        return DIFFICULTIES[self.difficulty_index]

    @property
    def cell_size(self) -> float:
        return self.board_pixels / self.maze.size

    def _fit_layout_to_display(self) -> None:
        self.window_width = WINDOW_WIDTH
        self.window_height = WINDOW_HEIGHT
        board_room_width = int(self.window_width * 0.7)
        board_room_height = self.window_height - (BOARD_MARGIN_Y * 2)

        available_board_pixels = int(min(BOARD_PIXELS, board_room_width, board_room_height))
        self.board_pixels = max(1, available_board_pixels)
        self.board_margin_x = BOARD_MARGIN_X
        self.board_margin_y = BOARD_MARGIN_Y
        self.side_panel_x = self.board_margin_x + self.board_pixels + SIDE_PANEL_GAP

    def run(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    running = self._handle_key(event.key)

            self._draw()
            pygame.display.flip()
            running = self._advance_after_comparison_delay()
            self.clock.tick(60)

        pygame.quit()

    def _load_level(self) -> None:
        self.maze = self.generator.generate(self.difficulty)
        self.tracker = PathTracker()
        self.optimal_path = shortest_path(self.maze)
        self.hint_cell = None
        self.comparison = None
        self.comparison_started_at = None

    def _handle_key(self, key: int) -> bool:
        if key == pygame.K_ESCAPE:
            return False
        if key == pygame.K_r:
            self._load_level()
            return True
        if self.comparison and key == pygame.K_n:
            return self._advance_or_finish()
        if key == pygame.K_h and not self.comparison:
            self._show_hint()
            return True
        if not self.comparison and key in _KEY_TO_DELTA:
            self._try_move(*_KEY_TO_DELTA[key])
        return True

    def _try_move(self, row_delta: int, col_delta: int) -> None:
        current = self.tracker.current
        destination = Cell(current.row + row_delta, current.col + col_delta)
        if not self.maze.can_move(current, destination):
            return
        self.tracker.move_to(destination)
        self.hint_cell = None
        if destination == self.maze.goal:
            self.comparison = self.comparer.compare(self.maze, self.tracker.as_tuple())
            self.comparison_started_at = pygame.time.get_ticks()
            self.store.save(self.difficulty, self.comparison)

    def _show_hint(self) -> None:
        path = shortest_path(self.maze, self.tracker.current, self.maze.goal)
        self.hint_cell = path[1] if len(path) > 1 else None

    def _advance_or_finish(self) -> bool:
        if self.difficulty_index == len(DIFFICULTIES) - 1:
            return False
        self.difficulty_index += 1
        self._load_level()
        return True

    def _advance_after_comparison_delay(self) -> bool:
        if (
            self.comparison is None
            or self.comparison_started_at is None
        ):
            return True
        elapsed_ms = pygame.time.get_ticks() - self.comparison_started_at
        if elapsed_ms >= COMPARISON_AUTO_ADVANCE_MS:
            return self._advance_or_finish()
        return True

    def _draw(self) -> None:
        self.screen.fill(BACKGROUND)
        self._draw_header()
        self._draw_board()
        self._draw_status()

    def _draw_header(self) -> None:
        title = self.title_font.render("Smart Maze", True, TEXT_COLOR)
        self.screen.blit(title, (self.side_panel_x, 35))
        title_two = self.title_font.render("Solver", True, TEXT_COLOR)
        self.screen.blit(title_two, (self.side_panel_x, 63))
        details = (
            f"{self.difficulty.name.title()}",
            f"{self.difficulty.size}x{self.difficulty.size}",
            f"{self.difficulty.possible_paths} solution path(s)",
        )
        for index, line in enumerate(details):
            text = self.body_font.render(line, True, MUTED_TEXT_COLOR)
            self.screen.blit(text, (self.side_panel_x, 112 + index * 24))

    def _draw_board(self) -> None:
        board = pygame.Rect(self.board_margin_x, self.board_margin_y, self.board_pixels, self.board_pixels)
        pygame.draw.rect(self.screen, BOARD_BACKGROUND, board, border_radius=8)
        self._draw_marker(self.maze.start, START_COLOR, 0.56)
        self._draw_marker(self.maze.goal, GOAL_COLOR, 0.56)

        if self.comparison:
            self._draw_path(self.comparison.optimal_path, OPTIMAL_PATH_COLOR, 8)
            self._draw_path(self.comparison.user_path, FINAL_USER_PATH_COLOR, 5)
        else:
            self._draw_path(self.tracker.path, USER_PATH_COLOR, 5)

        if self.hint_cell:
            self._draw_marker(self.hint_cell, HINT_COLOR, 0.36)
        self._draw_player()
        self._draw_walls()

    def _draw_status(self) -> None:
        y = 210
        if self.comparison:
            if self.difficulty_index == len(DIFFICULTIES) - 1:
                message_lines = (
                    "Congratulations!",
                    "You cleared",
                    "the extreme level.",
                    "Game complete.",
                )
            elif self.comparison.is_optimal:
                message_lines = ("Solved optimally.", "Advancing...")
            else:
                message_lines = (
                    f"Solved with {self.comparison.extra_steps} extra step(s). "
                    "Advancing...",
                )
        else:
            message_lines = ("Arrow keys: move", "H: hint", "R: new maze", "Esc: quit")

        for index, message in enumerate(message_lines):
            status = self.body_font.render(message, True, TEXT_COLOR)
            self.screen.blit(status, (self.side_panel_x, y + index * 24))

        if self.comparison:
            legend_lines = ("Orange: your path", "Green: shortest path")
            for index, legend in enumerate(legend_lines):
                legend_text = self.small_font.render(legend, True, MUTED_TEXT_COLOR)
                self.screen.blit(legend_text, (self.side_panel_x, y + 122 + index * 20))

    def _draw_path(self, path: list[Cell] | tuple[Cell, ...], color: tuple[int, int, int], width: int) -> None:
        if len(path) < 2:
            return
        points = [self._cell_center(cell) for cell in path]
        pygame.draw.lines(self.screen, color, False, points, width)

    def _draw_walls(self) -> None:
        size = self.maze.size
        left = self.board_margin_x
        top = self.board_margin_y
        board_end_x = left + self.board_pixels
        board_end_y = top + self.board_pixels
        pygame.draw.rect(
            self.screen,
            WALL_COLOR,
            pygame.Rect(left, top, self.board_pixels, self.board_pixels),
            width=WALL_THICKNESS,
            border_radius=8,
        )

        for row in range(size):
            for col in range(size):
                cell = Cell(row, col)
                x = left + col * self.cell_size
                y = top + row * self.cell_size
                right = Cell(row, col + 1)
                down = Cell(row + 1, col)
                if col < size - 1 and self.maze.has_wall_between(cell, right):
                    pygame.draw.line(self.screen, WALL_COLOR, (x + self.cell_size, y), (x + self.cell_size, y + self.cell_size), WALL_THICKNESS)
                if row < size - 1 and self.maze.has_wall_between(cell, down):
                    pygame.draw.line(self.screen, WALL_COLOR, (x, y + self.cell_size), (x + self.cell_size, y + self.cell_size), WALL_THICKNESS)

        pygame.draw.line(self.screen, WALL_COLOR, (left, top), (board_end_x, top), WALL_THICKNESS)
        pygame.draw.line(self.screen, WALL_COLOR, (left, board_end_y), (board_end_x, board_end_y), WALL_THICKNESS)
        pygame.draw.line(self.screen, WALL_COLOR, (left, top), (left, board_end_y), WALL_THICKNESS)
        pygame.draw.line(self.screen, WALL_COLOR, (board_end_x, top), (board_end_x, board_end_y), WALL_THICKNESS)

    def _draw_player(self) -> None:
        self._draw_marker(self.tracker.current, PLAYER_COLOR, 0.42)

    def _draw_marker(self, cell: Cell, color: tuple[int, int, int], scale: float) -> None:
        center = self._cell_center(cell)
        radius = max(5, int(self.cell_size * scale / 2))
        pygame.draw.circle(self.screen, color, center, radius)

    def _cell_center(self, cell: Cell) -> tuple[int, int]:
        return (
            int(self.board_margin_x + cell.col * self.cell_size + self.cell_size / 2),
            int(self.board_margin_y + cell.row * self.cell_size + self.cell_size / 2),
        )


_KEY_TO_DELTA = {
    pygame.K_UP: (-1, 0),
    pygame.K_DOWN: (1, 0),
    pygame.K_LEFT: (0, -1),
    pygame.K_RIGHT: (0, 1),
}


def main() -> None:
    SmartMazeGame().run()
