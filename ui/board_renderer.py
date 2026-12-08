import pygame

from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE
from utils.helpers import board_to_pixel

BOARD_BG_COLOR: tuple[int, int, int] = (34, 139, 34)
GRID_COLOR: tuple[int, int, int] = (0, 0, 0)
BLACK_DISC_COLOR: tuple[int, int, int] = (0, 0, 0)
WHITE_DISC_COLOR: tuple[int, int, int] = (255, 255, 255)
LEGAL_MOVE_COLOR: tuple[int, int, int] = (180, 220, 180)
LAST_MOVE_COLOR: tuple[int, int, int] = (220, 200, 80)


def _validate_int_pair(value: object, name: str) -> tuple[int, int]:
    """Validate that value is a 2-tuple of non-boolean integers."""
    if not isinstance(value, tuple) or len(value) != 2:
        raise TypeError(f"{name} must be a 2-tuple of integers.")
    if any(isinstance(item, bool) or not isinstance(item, int) for item in value):
        raise TypeError(f"{name} must be a 2-tuple of integers.")
    return (value[0], value[1])


def _is_in_bounds(cell: tuple[int, int]) -> bool:
    """Return True if (row, col) is within BOARD_SIZE."""
    row, col = cell
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def _validate_board(board: object) -> None:
    """Validate that board is a BOARD_SIZE x BOARD_SIZE grid of valid cell states."""
    if not isinstance(board, list) or len(board) != BOARD_SIZE:
        raise ValueError(f"board must be a list of {BOARD_SIZE} rows.")

    valid_cells = (EMPTY, BLACK, WHITE)
    for row in board:
        if not isinstance(row, list) or len(row) != BOARD_SIZE:
            raise ValueError(f"Each row in board must be a list of {BOARD_SIZE} cells.")
        for cell in row:
            if isinstance(cell, bool) or not isinstance(cell, int) or cell not in valid_cells:
                raise ValueError("Board cells must be EMPTY, BLACK, or WHITE.")


class BoardRenderer:
    """Stateless renderer for an 8x8 Othello board."""

    def __init__(
        self,
        board_origin: tuple[int, int],
        cell_size: int,
    ) -> None:
        self.board_origin: tuple[int, int] = _validate_int_pair(board_origin, "board_origin")
        if isinstance(cell_size, bool) or not isinstance(cell_size, int):
            raise TypeError("cell_size must be an integer.")
        if cell_size <= 0:
            raise ValueError("cell_size must be a positive integer.")
        self.cell_size: int = cell_size

    def draw(
        self,
        surface: pygame.Surface,
        board: list[list[int]],
        legal_moves: list[tuple[int, int]] | set[tuple[int, int]] | None = None,
        last_move: tuple[int, int] | None = None,
    ) -> None:
        """Render the board, last move highlight, grid, legal moves, and discs."""
        _validate_board(board)

        validated_last_move: tuple[int, int] | None = None
        if last_move is not None:
            validated_last_move = _validate_int_pair(last_move, "last_move")

        validated_legal_moves: list[tuple[int, int]] = []
        if legal_moves is not None:
            if not isinstance(legal_moves, (list, set)):
                raise TypeError("legal_moves must be a list, set, or None.")
            for move in legal_moves:
                validated_legal_moves.append(_validate_int_pair(move, "legal_moves item"))

        ox, oy = self.board_origin
        board_px = BOARD_SIZE * self.cell_size

        # 1. Board background
        pygame.draw.rect(surface, BOARD_BG_COLOR, pygame.Rect(ox, oy, board_px, board_px))

        # 2. Last move highlight, if valid
        if validated_last_move is not None and _is_in_bounds(validated_last_move):
            lx, ly = board_to_pixel(validated_last_move, self.board_origin, self.cell_size)
            pygame.draw.rect(
                surface,
                LAST_MOVE_COLOR,
                pygame.Rect(lx, ly, self.cell_size, self.cell_size),
            )

        # 3. Grid lines
        for i in range(BOARD_SIZE + 1):
            offset = i * self.cell_size
            pygame.draw.line(surface, GRID_COLOR, (ox, oy + offset), (ox + board_px, oy + offset))
            pygame.draw.line(surface, GRID_COLOR, (ox + offset, oy), (ox + offset, oy + board_px))

        # 4. Legal move indicators on valid empty cells
        max_cell_radius = (self.cell_size - 1) // 2
        indicator_radius = min(max(1, self.cell_size // 8), max_cell_radius)
        for move in validated_legal_moves:
            if _is_in_bounds(move):
                r, c = move
                if board[r][c] == EMPTY:
                    mx, my = board_to_pixel(move, self.board_origin, self.cell_size)
                    center = (mx + self.cell_size // 2, my + self.cell_size // 2)
                    pygame.draw.circle(surface, LEGAL_MOVE_COLOR, center, indicator_radius)

        # 5. Black and white discs
        disc_radius = min(max(1, int(self.cell_size * 0.4)), max_cell_radius)
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                cell = board[row][col]
                if cell in (BLACK, WHITE):
                    cx, cy = board_to_pixel((row, col), self.board_origin, self.cell_size)
                    center = (cx + self.cell_size // 2, cy + self.cell_size // 2)
                    color = BLACK_DISC_COLOR if cell == BLACK else WHITE_DISC_COLOR
                    pygame.draw.circle(surface, color, center, disc_radius)
