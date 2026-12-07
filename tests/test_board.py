import pytest

from game.board import copy_board, get_flipped_discs, initialize_board
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


# --- A. Board Initialization ---


def test_initialize_board_dimensions_types_and_starting_discs() -> None:
    """Verify initialize_board() returns an 8x8 list of ints with standard center discs."""
    board = initialize_board()

    assert isinstance(board, list)
    assert len(board) == BOARD_SIZE
    assert all(isinstance(row, list) and len(row) == BOARD_SIZE for row in board)

    expected_center = {
        (3, 3): WHITE,
        (3, 4): BLACK,
        (4, 3): BLACK,
        (4, 4): WHITE,
    }
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if (r, c) in expected_center:
                assert board[r][c] == expected_center[(r, c)]
            else:
                assert board[r][c] == EMPTY


# --- B. Board Copying ---


def test_copy_board_creates_independent_deep_row_copy() -> None:
    """Verify copy_board() matches values and mutating either board leaves the other intact."""
    original = initialize_board()
    copied = copy_board(original)

    assert copied == original
    assert copied is not original
    assert all(c_row is not o_row for c_row, o_row in zip(copied, original))

    copied[0][0] = BLACK
    assert original[0][0] == EMPTY

    original[7][7] = WHITE
    assert copied[7][7] == EMPTY


# --- C. Board Queries (get_flipped_discs) ---


@pytest.mark.parametrize(
    ("player", "move", "expected"),
    [
        (BLACK, (2, 3), [(3, 3)]),
        (BLACK, (3, 2), [(3, 3)]),
        (BLACK, (4, 5), [(4, 4)]),
        (BLACK, (5, 4), [(4, 4)]),
        (WHITE, (2, 4), [(3, 4)]),
        (WHITE, (3, 5), [(3, 4)]),
        (WHITE, (4, 2), [(4, 3)]),
        (WHITE, (5, 3), [(4, 3)]),
    ],
)
def test_get_flipped_discs_opening_moves(
    player: int, move: tuple[int, int], expected: list[tuple[int, int]]
) -> None:
    """Verify get_flipped_discs() returns exact captured discs for all opening moves."""
    board = initialize_board()
    assert get_flipped_discs(board, move, player) == expected


def test_get_flipped_discs_captures_in_all_eight_directions() -> None:
    """Verify get_flipped_discs() captures opponent discs along all 8 directions."""
    board = _empty_board()
    directions = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1),
    ]
    expected = set()
    for dr, dc in directions:
        board[3 + dr][3 + dc] = WHITE
        board[3 + 2 * dr][3 + 2 * dc] = BLACK
        expected.add((3 + dr, 3 + dc))

    flipped = get_flipped_discs(board, (3, 3), BLACK)
    assert set(flipped) == expected
    assert len(flipped) == 8


@pytest.mark.parametrize(
    ("move", "player"),
    [
        ((0, 0), BLACK),    # empty cell, no adjacent opponent
        ((3, 3), BLACK),    # occupied cell
        ((-1, 0), BLACK),   # out of bounds
        ((8, 8), WHITE),    # out of bounds
        ((2, 3), 0),        # invalid player EMPTY
        ((2, 3), None),     # invalid player None
        ((2, 3), "BLACK"),  # invalid player str
    ],
)
def test_get_flipped_discs_returns_empty_for_invalid_or_non_capturing_inputs(
    move: tuple[int, int], player: object
) -> None:
    """Verify get_flipped_discs() returns [] for occupied, out-of-bounds, or invalid player."""
    board = initialize_board()
    assert get_flipped_discs(board, move, player) == []  # type: ignore[arg-type]


# --- D. State Safety ---


def test_get_flipped_discs_does_not_mutate_board() -> None:
    """Verify get_flipped_discs() leaves the input board unchanged."""
    board = initialize_board()
    saved = copy_board(board)
    get_flipped_discs(board, (2, 3), BLACK)
    assert board == saved
