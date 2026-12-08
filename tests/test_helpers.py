import pytest

from utils.constants import BLACK, EMPTY, WHITE
from utils.helpers import board_to_pixel, format_player_name, pixel_to_board


# --- pixel_to_board ---


@pytest.mark.parametrize(
    ("pos", "origin", "cell_size", "expected"),
    [
        ((0, 0), (0, 0), 50, (0, 0)),
        ((49, 49), (0, 0), 50, (0, 0)),
        ((50, 50), (0, 0), 50, (1, 1)),
        ((399, 399), (0, 0), 50, (7, 7)),
        ((100, 200), (100, 200), 60, (0, 0)),
        ((100 + 7 * 60 + 59, 200 + 7 * 60 + 59), (100, 200), 60, (7, 7)),
        ((100 + 3 * 40, 200 + 5 * 40), (100, 200), 40, (5, 3)),
    ],
)
def test_pixel_to_board_valid_positions_and_boundaries(
    pos: tuple[int, int],
    origin: tuple[int, int],
    cell_size: int,
    expected: tuple[int, int],
) -> None:
    """Verify inclusive top-left and exclusive bottom-right cell boundaries."""
    assert pixel_to_board(pos, origin, cell_size) == expected


@pytest.mark.parametrize(
    ("pos", "origin", "cell_size"),
    [
        ((-1, 0), (0, 0), 50),
        ((0, -1), (0, 0), 50),
        ((400, 0), (0, 0), 50),
        ((0, 400), (0, 0), 50),
        ((400, 400), (0, 0), 50),
        ((99, 200), (100, 200), 50),
        ((100, 199), (100, 200), 50),
        ((500, 200), (100, 200), 50),
    ],
)
def test_pixel_to_board_outside_board_returns_none(
    pos: tuple[int, int], origin: tuple[int, int], cell_size: int
) -> None:
    """Verify positions outside the board return None."""
    assert pixel_to_board(pos, origin, cell_size) is None


@pytest.mark.parametrize("bad_cell_size", [0, -1, -50, True, False, 50.0, "50", None])
def test_pixel_to_board_invalid_cell_size_returns_none(bad_cell_size: object) -> None:
    """Verify cell_size <= 0, booleans, or non-ints return None."""
    assert pixel_to_board((10, 10), (0, 0), bad_cell_size) is None  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad_pair",
    [(10,), (10, 10, 10), [10, 10], (True, 0), (0, False), ("10", 10), None],
)
def test_pixel_to_board_malformed_pos_or_origin_returns_none(bad_pair: object) -> None:
    """Verify malformed pos or board_origin returns None."""
    assert pixel_to_board(bad_pair, (0, 0), 50) is None  # type: ignore[arg-type]
    assert pixel_to_board((10, 10), bad_pair, 50) is None  # type: ignore[arg-type]


# --- board_to_pixel ---


@pytest.mark.parametrize(
    ("cell", "origin", "cell_size", "expected"),
    [
        ((0, 0), (0, 0), 50, (0, 0)),
        ((7, 7), (0, 0), 50, (350, 350)),
        ((2, 5), (100, 200), 40, (300, 280)),
    ],
)
def test_board_to_pixel_valid_mappings(
    cell: tuple[int, int],
    origin: tuple[int, int],
    cell_size: int,
    expected: tuple[int, int],
) -> None:
    """Verify (row, col) maps to top-left (x, y) pixel coordinates."""
    assert board_to_pixel(cell, origin, cell_size) == expected


@pytest.mark.parametrize(
    "bad_cell",
    [(-1, 0), (0, -1), (8, 0), (0, 8), (True, 0), (0, False), ("0", 0)],
)
def test_board_to_pixel_rejects_invalid_and_boolean_coordinates(
    bad_cell: tuple[object, object],
) -> None:
    """Verify out-of-range, non-int, and boolean coordinates raise ValueError."""
    with pytest.raises(ValueError, match="cell coordinates"):
        board_to_pixel(bad_cell, (0, 0), 50)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_size", [0, -10, True, False])
def test_board_to_pixel_rejects_invalid_cell_size(bad_size: object) -> None:
    """Verify cell_size <= 0 or boolean raises ValueError."""
    with pytest.raises(ValueError, match="cell_size"):
        board_to_pixel((0, 0), (0, 0), bad_size)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "bad_origin",
    [(0,), (0, 0, 0), [0, 0], (True, 0), (0, False), ("0", 0), None],
)
def test_board_to_pixel_rejects_invalid_board_origin(bad_origin: object) -> None:
    """Verify malformed or boolean board_origin raises ValueError."""
    with pytest.raises(ValueError, match="board_origin"):
        board_to_pixel((0, 0), bad_origin, 50)  # type: ignore[arg-type]


# --- format_player_name ---


@pytest.mark.parametrize(
    ("player", "expected"),
    [
        (BLACK, "Black"),
        (WHITE, "White"),
        (None, "Draw"),
    ],
)
def test_format_player_name_valid_inputs(player: int | None, expected: str) -> None:
    """Verify BLACK, WHITE, and None format to 'Black', 'White', and 'Draw'."""
    assert format_player_name(player) == expected


@pytest.mark.parametrize("bad_player", [EMPTY, 2, -2, True, False, "BLACK", "White"])
def test_format_player_name_rejects_invalid_inputs(bad_player: object) -> None:
    """Verify EMPTY, booleans, strings, and other invalid values raise ValueError."""
    with pytest.raises(ValueError, match="player must be BLACK, WHITE, or None"):
        format_player_name(bad_player)  # type: ignore[arg-type]
