import os
from collections.abc import Generator

import pygame
import pytest

from ui.board_renderer import (
    BLACK_DISC_COLOR,
    BOARD_BG_COLOR,
    GRID_COLOR,
    LAST_MOVE_COLOR,
    LEGAL_MOVE_COLOR,
    WHITE_DISC_COLOR,
    BoardRenderer,
)
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


@pytest.fixture(scope="module", autouse=True)
def pygame_headless() -> Generator[None, None, None]:
    """Initialize and clean up Pygame in headless dummy video mode."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    yield
    pygame.quit()


def _make_empty_board() -> list[list[int]]:
    """Return an 8x8 board filled with EMPTY."""
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def _make_starting_board() -> list[list[int]]:
    """Return a standard 8x8 Othello starting board."""
    board = _make_empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE
    return board


# --- Initialization ---


def test_board_renderer_valid_initialization() -> None:
    """Verify valid board_origin and cell_size are stored."""
    renderer = BoardRenderer((50, 80), 60)
    assert renderer.board_origin == (50, 80)
    assert renderer.cell_size == 60


@pytest.mark.parametrize(
    "bad_origin",
    [(50,), (50, 80, 10), [50, 80], "50,80", None, (True, 80), (50, False)],
)
def test_board_renderer_rejects_invalid_origin(bad_origin: object) -> None:
    """Verify malformed, non-tuple, or boolean board_origin raises TypeError."""
    with pytest.raises(TypeError, match="board_origin"):
        BoardRenderer(bad_origin, 50)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_size", [True, False, 50.0, "50", None])
def test_board_renderer_rejects_invalid_cell_size_type(bad_size: object) -> None:
    """Verify non-int or boolean cell_size raises TypeError."""
    with pytest.raises(TypeError, match="cell_size"):
        BoardRenderer((0, 0), bad_size)  # type: ignore[arg-type]


@pytest.mark.parametrize("non_positive_size", [0, -1, -50])
def test_board_renderer_rejects_non_positive_cell_size(non_positive_size: int) -> None:
    """Verify cell_size <= 0 raises ValueError."""
    with pytest.raises(ValueError, match="cell_size"):
        BoardRenderer((0, 0), non_positive_size)


# --- Board validation ---


def test_draw_accepts_empty_and_starting_boards() -> None:
    """Verify valid empty and starting boards render without error."""
    renderer = BoardRenderer((10, 10), 40)
    surface = pygame.Surface((400, 400))
    renderer.draw(surface, _make_empty_board())
    renderer.draw(surface, _make_starting_board())


@pytest.mark.parametrize(
    "bad_board",
    [
        [],
        [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE - 1)],
        [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE + 1)],
        "not a board",
    ],
)
def test_draw_rejects_invalid_board_dimensions(bad_board: object) -> None:
    """Verify boards without BOARD_SIZE rows raise ValueError."""
    renderer = BoardRenderer((0, 0), 40)
    surface = pygame.Surface((400, 400))
    with pytest.raises(ValueError, match="board"):
        renderer.draw(surface, bad_board)  # type: ignore[arg-type]


def test_draw_rejects_invalid_row_dimensions() -> None:
    """Verify rows without BOARD_SIZE cells raise ValueError."""
    renderer = BoardRenderer((0, 0), 40)
    surface = pygame.Surface((400, 400))
    board = _make_empty_board()
    board[0] = [EMPTY] * (BOARD_SIZE - 1)
    with pytest.raises(ValueError, match="row"):
        renderer.draw(surface, board)


@pytest.mark.parametrize("bad_cell", [2, -2, "X", None, True, False])
def test_draw_rejects_invalid_and_boolean_cell_values(bad_cell: object) -> None:
    """Verify invalid or boolean cell values raise ValueError."""
    renderer = BoardRenderer((0, 0), 40)
    surface = pygame.Surface((400, 400))
    board = _make_empty_board()
    board[2][3] = bad_cell  # type: ignore[assignment]
    with pytest.raises(ValueError, match="Board cells"):
        renderer.draw(surface, board)


# --- Rendering ---


def test_draw_background_and_discs() -> None:
    """Verify background, black disc, and white disc colors at known interior points."""
    renderer = BoardRenderer((20, 20), 50)
    surface = pygame.Surface((500, 500))
    board = _make_starting_board()

    renderer.draw(surface, board)

    # Empty cell (0, 0) center -> background
    assert surface.get_at((20 + 25, 20 + 25))[:3] == BOARD_BG_COLOR
    # Black disc at (3, 4) -> x = 20 + 4*50 + 25, y = 20 + 3*50 + 25
    assert surface.get_at((20 + 4 * 50 + 25, 20 + 3 * 50 + 25))[:3] == BLACK_DISC_COLOR
    # White disc at (3, 3) -> x = 20 + 3*50 + 25, y = 20 + 3*50 + 25
    assert surface.get_at((20 + 3 * 50 + 25, 20 + 3 * 50 + 25))[:3] == WHITE_DISC_COLOR


def test_draw_legal_moves_on_empty_cells_only() -> None:
    """Verify legal move indicators appear on empty cells and not on occupied cells."""
    renderer = BoardRenderer((0, 0), 50)
    surface = pygame.Surface((400, 400))
    board = _make_starting_board()

    renderer.draw(surface, board, legal_moves=[(2, 3), (3, 3)])

    # (2, 3) is empty -> legal move indicator at center
    assert surface.get_at((3 * 50 + 25, 2 * 50 + 25))[:3] == LEGAL_MOVE_COLOR
    # (3, 3) is WHITE -> disc remains WHITE_DISC_COLOR
    assert surface.get_at((3 * 50 + 25, 3 * 50 + 25))[:3] == WHITE_DISC_COLOR


def test_draw_last_move_highlight_and_none() -> None:
    """Verify last_move highlights the cell and last_move=None is handled safely."""
    renderer = BoardRenderer((0, 0), 50)
    surface = pygame.Surface((400, 400))
    board = _make_starting_board()

    renderer.draw(surface, board, last_move=(3, 4))
    # Corner of cell (3, 4) away from disc center -> LAST_MOVE_COLOR
    assert surface.get_at((4 * 50 + 2, 3 * 50 + 2))[:3] == LAST_MOVE_COLOR

    # last_move=None (e.g. after a pass)
    renderer.draw(surface, board, last_move=None)
    assert surface.get_at((4 * 50 + 2, 3 * 50 + 2))[:3] == BOARD_BG_COLOR


def test_draw_ignores_out_of_bounds_legal_moves_and_last_move() -> None:
    """Verify out-of-bounds coordinates in legal_moves and last_move are ignored."""
    renderer = BoardRenderer((0, 0), 40)
    surface = pygame.Surface((400, 400))
    board = _make_empty_board()

    renderer.draw(surface, board, legal_moves=[(-1, 0), (8, 8)], last_move=(9, 9))
    assert surface.get_at((20, 20))[:3] == BOARD_BG_COLOR


def test_draw_small_cell_size_preserves_grid_boundaries() -> None:
    """Verify small cell_size values clamp radii so discs and indicators stay inside cells."""
    origin = (0, 0)
    ox, oy = origin
    for cell_size in (2, 4, 6):
        renderer = BoardRenderer(origin, cell_size)
        surface = pygame.Surface((60, 60))
        board = _make_starting_board()
        renderer.draw(surface, board, legal_moves=[(2, 3)], last_move=(3, 4))

        # Grid lines at cell boundaries must remain GRID_COLOR
        assert surface.get_at((ox + 3 * cell_size, oy + 3 * cell_size + cell_size // 2))[:3] == GRID_COLOR
        assert surface.get_at((ox + 3 * cell_size + cell_size // 2, oy + 2 * cell_size))[:3] == GRID_COLOR

        if cell_size >= 4:
            # Discs and legal move indicators have nonzero radius and appear at cell centers
            assert surface.get_at((ox + 3 * cell_size + cell_size // 2, oy + 3 * cell_size + cell_size // 2))[:3] == WHITE_DISC_COLOR
            assert surface.get_at((ox + 4 * cell_size + cell_size // 2, oy + 3 * cell_size + cell_size // 2))[:3] == BLACK_DISC_COLOR
            assert surface.get_at((ox + 3 * cell_size + cell_size // 2, oy + 2 * cell_size + cell_size // 2))[:3] == LEGAL_MOVE_COLOR


def test_draw_does_not_mutate_board_or_legal_moves() -> None:
    """Verify draw() leaves input board and legal_moves unchanged."""
    renderer = BoardRenderer((0, 0), 40)
    surface = pygame.Surface((400, 400))
    board = _make_starting_board()
    board_snapshot = [row[:] for row in board]
    legal_moves = [(2, 3), (3, 2)]
    legal_snapshot = list(legal_moves)

    renderer.draw(surface, board, legal_moves=legal_moves, last_move=(3, 4))

    assert board == board_snapshot
    assert legal_moves == legal_snapshot
