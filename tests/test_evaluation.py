import pytest

from ai.evaluation import (
    calculate_corner_score,
    calculate_disc_difference,
    calculate_edge_score,
    calculate_mobility_score,
    calculate_stability_score,
    evaluate_board,
    get_factor_breakdown,
    get_game_phase,
)
from game.board import copy_board, initialize_board
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def _board_with_occupied(count: int) -> list[list[int]]:
    """Create a deterministic 8x8 board with `count` alternating discs."""
    board = _empty_board()
    placed = 0
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if placed >= count:
                return board
            board[r][c] = BLACK if placed % 2 == 0 else WHITE
            placed += 1
    return board


# --- A. Player Validation ---


@pytest.mark.parametrize(
    "func",
    [
        calculate_corner_score,
        calculate_mobility_score,
        calculate_disc_difference,
        calculate_edge_score,
        calculate_stability_score,
        get_factor_breakdown,
        evaluate_board,
    ],
)
@pytest.mark.parametrize("invalid_player", [0, 2, -2, None, "BLACK", True, False])
def test_invalid_player_raises_value_error(func, invalid_player: object) -> None:
    """Verify all public evaluation functions reject invalid player values and booleans."""
    board = initialize_board()
    with pytest.raises(ValueError, match="player must be BLACK or WHITE"):
        func(board, invalid_player)


@pytest.mark.parametrize("player", [BLACK, WHITE])
def test_valid_players_accepted_on_initial_board(player: int) -> None:
    """Verify BLACK and WHITE are accepted and return 0.0 on the symmetric initial board."""
    board = initialize_board()
    assert evaluate_board(board, player) == 0.0


# --- B. Game Phase ---


@pytest.mark.parametrize(
    ("occupied", "expected_phase"),
    [
        (0, "opening"),
        (4, "opening"),
        (20, "opening"),
        (21, "middlegame"),
        (48, "middlegame"),
        (49, "endgame"),
        (64, "endgame"),
    ],
)
def test_get_game_phase_boundaries(occupied: int, expected_phase: str) -> None:
    """Verify opening (<=20), middlegame (21..48), and endgame (>=49) phase boundaries."""
    board = _board_with_occupied(occupied)
    assert get_game_phase(board) == expected_phase


# --- C. Corner Score ---


def test_corner_score_neutral_on_initial_board() -> None:
    """Verify initial board has neutral corner score 0.0."""
    board = initialize_board()
    assert calculate_corner_score(board, BLACK) == 0.0
    assert calculate_corner_score(board, WHITE) == 0.0


def test_corner_score_player_vs_opponent_corner_control() -> None:
    """Verify +1.0 for player corner and -1.0 for opponent corner."""
    board = _empty_board()
    board[0][0] = BLACK
    assert calculate_corner_score(board, BLACK) == 1.0
    assert calculate_corner_score(board, WHITE) == -1.0


def test_corner_score_x_and_c_square_penalties_when_corner_empty() -> None:
    """Verify X-square (-0.5) and C-square (-0.25) penalties apply when corner is EMPTY."""
    board = _empty_board()
    board[1][1] = BLACK  # X-square for empty (0, 0) -> -0.5
    board[0][1] = BLACK  # C-square for empty (0, 0) -> -0.25
    board[1][0] = WHITE  # Opponent C-square for empty (0, 0) -> +0.25

    assert calculate_corner_score(board, BLACK) == -0.5
    assert calculate_corner_score(board, WHITE) == 0.5


def test_corner_score_no_adjacent_penalties_when_corner_occupied() -> None:
    """Verify X-square and C-square penalties are not applied once the corner is occupied."""
    board = _empty_board()
    board[0][0] = BLACK
    board[1][1] = BLACK
    board[0][1] = WHITE
    assert calculate_corner_score(board, BLACK) == 1.0


# --- D. Mobility Score ---


def test_mobility_score_equal_on_initial_board() -> None:
    """Verify initial board has equal mobility (4 vs 4 -> 0.0)."""
    board = initialize_board()
    assert calculate_mobility_score(board, BLACK) == 0.0
    assert calculate_mobility_score(board, WHITE) == 0.0


def test_mobility_score_when_one_player_has_zero_moves() -> None:
    """Verify mobility score when BLACK has 0 legal moves and WHITE has 1 legal move."""
    board = _empty_board()
    board[0][0] = WHITE
    board[0][1] = BLACK
    assert calculate_mobility_score(board, BLACK) == -1.0
    assert calculate_mobility_score(board, WHITE) == 1.0


def test_mobility_score_different_nonzero_move_counts() -> None:
    """Verify exact mobility score when BLACK has 5 legal moves and WHITE has 3."""
    board = _empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[3][5] = WHITE
    board[4][3] = BLACK
    board[4][4] = WHITE

    # BLACK legal moves (5): (2, 3), (3, 2), (3, 6), (4, 5), (5, 4)
    # WHITE legal moves (3): (2, 4), (4, 2), (5, 3)
    assert calculate_mobility_score(board, BLACK) == 2.0
    assert calculate_mobility_score(board, WHITE) == -2.0


# --- E. Disc Difference ---


def test_disc_difference_equal_on_initial_board() -> None:
    """Verify equal disc count returns 0.0."""
    board = initialize_board()
    assert calculate_disc_difference(board, BLACK) == 0.0
    assert calculate_disc_difference(board, WHITE) == 0.0


def test_disc_difference_black_and_white_advantage() -> None:
    """Verify positive difference for leading player and negative for trailing player."""
    board = initialize_board()
    board[2][3] = BLACK
    board[3][3] = BLACK  # 4 BLACK vs 1 WHITE -> +3 / -3
    assert calculate_disc_difference(board, BLACK) == 3.0
    assert calculate_disc_difference(board, WHITE) == -3.0


# --- F. Edge Score ---


def test_edge_score_excludes_corners() -> None:
    """Verify corner discs do not contribute to edge score."""
    board = _empty_board()
    board[0][0] = BLACK
    board[0][7] = WHITE
    board[7][0] = BLACK
    board[7][7] = WHITE
    assert calculate_edge_score(board, BLACK) == 0.0


def test_edge_score_ownership_difference_and_equality() -> None:
    """Verify non-corner edge discs are counted symmetrically."""
    board = _empty_board()
    board[0][2] = BLACK
    board[7][4] = BLACK
    board[3][0] = WHITE
    assert calculate_edge_score(board, BLACK) == 1.0
    assert calculate_edge_score(board, WHITE) == -1.0

    board[4][7] = WHITE
    assert calculate_edge_score(board, BLACK) == 0.0


# --- G. Stability Score ---


def test_stability_score_corner_anchored_edges_only() -> None:
    """Verify corners score 1.0 and contiguous corner-anchored edge discs score 0.5."""
    board = _empty_board()
    board[0][0] = BLACK
    board[0][1] = BLACK
    board[0][2] = BLACK
    board[1][0] = BLACK
    # Unanchored edge disc should not contribute to stability
    board[0][5] = WHITE
    # 1 corner (1.0) + 3 anchored edge discs (1.5) = 2.5
    assert calculate_stability_score(board, BLACK) == 2.5
    assert calculate_stability_score(board, WHITE) == -2.5


def test_stability_score_deduplicates_edge_between_two_corners() -> None:
    """Verify shared horizontal edge discs between two owned corners are counted only once."""
    board = _empty_board()
    for col in range(BOARD_SIZE):
        board[0][col] = BLACK
    # 2 corners (2.0) + 6 unique interior edge discs (3.0) = 5.0
    assert calculate_stability_score(board, BLACK) == 5.0


def test_stability_score_deduplicates_vertical_edge_between_two_corners() -> None:
    """Verify shared vertical edge discs between two owned corners are counted only once."""
    board = _empty_board()
    for row in range(BOARD_SIZE):
        board[row][0] = BLACK
    # 2 corners (2.0) + 6 unique interior edge discs (3.0) = 5.0
    assert calculate_stability_score(board, BLACK) == 5.0
    assert calculate_stability_score(board, WHITE) == -5.0


# --- H. Factor Breakdown and Final Evaluation ---


def test_factor_breakdown_structure_and_sum_matches_evaluate_board() -> None:
    """Verify breakdown keys, float types, and exact sum equality with evaluate_board()."""
    board = _empty_board()
    board[0][0] = BLACK
    board[0][1] = BLACK
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE

    breakdown = get_factor_breakdown(board, BLACK)
    assert set(breakdown.keys()) == {"corner", "mobility", "disc", "edge", "stability"}
    assert all(isinstance(value, float) for value in breakdown.values())
    assert evaluate_board(board, BLACK) == pytest.approx(sum(breakdown.values()))


@pytest.mark.parametrize(
    ("occupied", "disc_w", "mobility_w", "stability_w"),
    [
        (10, 1, 15, 10),   # opening (<= 20)
        (30, 2, 10, 10),   # middlegame (21..48)
        (54, 15, 5, 15),   # endgame (> 48)
    ],
)
def test_evaluate_board_uses_phase_dependent_weights(
    occupied: int, disc_w: int, mobility_w: int, stability_w: int
) -> None:
    """Verify literal disc, mobility, and stability weights across all three phases."""
    board = _board_with_occupied(occupied - 2)
    # Place 2 extra BLACK discs in empty cells so disc_diff == +2.0
    placed = 0
    for r in range(BOARD_SIZE - 1, -1, -1):
        for c in range(BOARD_SIZE - 1, -1, -1):
            if board[r][c] == EMPTY and placed < 2:
                board[r][c] = BLACK
                placed += 1

    breakdown = get_factor_breakdown(board, BLACK)
    assert breakdown["disc"] == float(disc_w * 2)
    assert breakdown["mobility"] == float(mobility_w * calculate_mobility_score(board, BLACK))
    assert breakdown["stability"] == float(stability_w * calculate_stability_score(board, BLACK))


def test_evaluate_board_is_zero_sum_between_players() -> None:
    """Verify evaluate_board(board, BLACK) == -evaluate_board(board, WHITE)."""
    board = _empty_board()
    board[0][0] = BLACK
    board[0][1] = BLACK
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE
    assert evaluate_board(board, BLACK) == -evaluate_board(board, WHITE)


def test_evaluate_board_does_not_modify_input_board() -> None:
    """Verify evaluate_board() leaves the input board unchanged."""
    board = initialize_board()
    board[0][0] = BLACK
    saved = copy_board(board)

    evaluate_board(board, BLACK)
    evaluate_board(board, WHITE)
    assert board == saved


def test_get_factor_breakdown_does_not_modify_input_board() -> None:
    """Verify get_factor_breakdown() leaves the input board unchanged."""
    board = initialize_board()
    board[0][0] = BLACK
    saved = copy_board(board)

    get_factor_breakdown(board, BLACK)
    get_factor_breakdown(board, WHITE)
    assert board == saved
