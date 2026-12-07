import pytest

from ai.evaluation import evaluate_board
from ai.minimax import choose_best_move, minimax
from game.board import copy_board, initialize_board
from game.rules import get_legal_moves, make_move
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


# --- A. Input Validation ---


@pytest.mark.parametrize("invalid_player", [0, 2, -2, None, "BLACK", True, False])
def test_minimax_rejects_invalid_players(invalid_player: object) -> None:
    """Verify minimax() raises ValueError for invalid current_player or maximizing_player."""
    board = initialize_board()
    with pytest.raises(ValueError, match="current_player must be BLACK or WHITE"):
        minimax(board, 1, invalid_player, BLACK)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="maximizing_player must be BLACK or WHITE"):
        minimax(board, 1, BLACK, invalid_player)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_depth", [-1, -5, True, False, 1.5, "1", None])
def test_minimax_rejects_invalid_depth(invalid_depth: object) -> None:
    """Verify minimax() raises ValueError for negative, boolean, or non-integer depth."""
    board = initialize_board()
    with pytest.raises(ValueError, match="depth must be a non-negative integer"):
        minimax(board, invalid_depth, BLACK, BLACK)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_player", [0, 2, None, "WHITE", True, False])
def test_choose_best_move_rejects_invalid_player(invalid_player: object) -> None:
    """Verify choose_best_move() raises ValueError for invalid player."""
    board = initialize_board()
    with pytest.raises(ValueError, match="player must be BLACK or WHITE"):
        choose_best_move(board, invalid_player, 1)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_depth", [0, -1, True, False, 1.5, "2", None])
def test_choose_best_move_rejects_invalid_depth(invalid_depth: object) -> None:
    """Verify choose_best_move() raises ValueError for non-positive, boolean, or non-int depth."""
    board = initialize_board()
    with pytest.raises(ValueError, match="depth must be a positive integer"):
        choose_best_move(board, BLACK, invalid_depth)  # type: ignore[arg-type]


# --- B. MAX and MIN Behavior ---


def test_minimax_max_node_selects_highest_evaluation() -> None:
    """Verify MAX node returns the maximum evaluation from maximizing_player's perspective."""
    board = _empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[3][5] = WHITE
    board[4][3] = BLACK
    board[4][4] = WHITE

    legal_moves = get_legal_moves(board, BLACK)
    expected_max = max(
        evaluate_board(make_move(board, move, BLACK), BLACK) for move in legal_moves
    )
    assert minimax(board, 1, BLACK, BLACK) == expected_max


def test_minimax_min_node_selects_lowest_evaluation_from_root_perspective() -> None:
    """Verify MIN node minimizes maximizing_player's evaluation rather than its own."""
    board = _empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[3][5] = WHITE
    board[4][3] = BLACK
    board[4][4] = WHITE

    legal_moves = get_legal_moves(board, WHITE)
    expected_min = min(
        evaluate_board(make_move(board, move, WHITE), BLACK) for move in legal_moves
    )
    assert minimax(board, 1, WHITE, BLACK) == expected_min


# --- C. Depth Handling ---


def test_minimax_depth_zero_returns_static_evaluation() -> None:
    """Verify depth=0 returns evaluate_board(board, maximizing_player) without searching."""
    board = initialize_board()
    assert minimax(board, 0, BLACK, BLACK) == evaluate_board(board, BLACK)
    assert minimax(board, 0, WHITE, BLACK) == evaluate_board(board, BLACK)


def test_minimax_depth_1_and_depth_2_and_depth_3() -> None:
    """Verify minimax() at depths 1, 2, and 3 matches recursive MAX/MIN backing up."""
    board = _empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[3][5] = WHITE
    board[4][3] = BLACK
    board[4][4] = WHITE

    legal_moves = get_legal_moves(board, BLACK)
    expected_d2 = max(
        minimax(make_move(board, move, BLACK), 1, WHITE, BLACK) for move in legal_moves
    )
    assert minimax(board, 2, BLACK, BLACK) == expected_d2

    score_d3 = minimax(initialize_board(), 3, BLACK, BLACK)
    assert isinstance(score_d3, float)


# --- D. Terminal Positions ---


def test_minimax_and_choose_best_move_on_full_board() -> None:
    """Verify full board returns static evaluation in minimax() and None in choose_best_move()."""
    full_board = [
        [BLACK if (r + c) % 2 == 0 else WHITE for c in range(BOARD_SIZE)]
        for r in range(BOARD_SIZE)
    ]
    assert minimax(full_board, 3, BLACK, BLACK) == evaluate_board(full_board, BLACK)
    assert choose_best_move(full_board, BLACK, 2) is None


def test_minimax_and_choose_best_move_when_neither_player_has_moves() -> None:
    """Verify non-full deadlock board returns static evaluation and None."""
    board = _empty_board()
    board[0][0] = BLACK
    board[0][1] = BLACK

    assert minimax(board, 3, BLACK, BLACK) == evaluate_board(board, BLACK)
    assert choose_best_move(board, BLACK, 2) is None


# --- E. Pass Handling ---


def test_minimax_pass_turn_passes_to_opponent_and_consumes_one_ply() -> None:
    """Verify forced pass recurses to opponent at depth - 1 without mutating board."""
    board = _empty_board()
    board[0][0] = WHITE
    board[0][1] = BLACK

    assert get_legal_moves(board, BLACK) == []
    assert get_legal_moves(board, WHITE) == [(0, 2)]

    # At depth 1, passing consumes 1 ply -> reaches depth 0 static evaluation.
    assert minimax(board, 1, BLACK, BLACK) == evaluate_board(board, BLACK)
    # At depth 2, passing recurses to WHITE at depth 1.
    assert minimax(board, 2, BLACK, BLACK) == minimax(board, 1, WHITE, BLACK)
    # At the root, choose_best_move returns None when current player must pass.
    assert choose_best_move(board, BLACK, 2) is None


# --- F. choose_best_move() ---


def test_choose_best_move_returns_legal_move_on_initial_board() -> None:
    """Verify choose_best_move() returns a valid legal move on the starting board."""
    board = initialize_board()
    legal_moves = get_legal_moves(board, BLACK)
    for depth in (1, 2):
        move = choose_best_move(board, BLACK, depth)
        assert move in legal_moves


def test_choose_best_move_prefers_corner_capture_on_controlled_board() -> None:
    """Verify choose_best_move() selects a corner-capturing move over a non-corner move."""
    board = _empty_board()
    board[0][1] = WHITE
    board[0][2] = BLACK
    board[3][3] = WHITE
    board[3][4] = BLACK
    # Legal moves for BLACK include (0, 0) [corner!] and (3, 2) [non-corner].
    move = choose_best_move(board, BLACK, 1)
    assert move == (0, 0)


# --- G. Board Immutability ---


def test_minimax_does_not_modify_input_board() -> None:
    """Verify minimax() leaves the input board unchanged."""
    board = initialize_board()
    saved = copy_board(board)
    minimax(board, 2, BLACK, BLACK)
    assert board == saved


def test_choose_best_move_does_not_modify_input_board() -> None:
    """Verify choose_best_move() leaves the input board unchanged."""
    board = initialize_board()
    saved = copy_board(board)
    choose_best_move(board, BLACK, 2)
    assert board == saved
