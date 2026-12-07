import math

import pytest

from ai.alpha_beta import (
    alpha_beta,
    choose_best_move,
    choose_best_move_with_score,
)
from ai.evaluation import evaluate_board
from ai.minimax import choose_best_move as minimax_choose_best_move
from ai.minimax import minimax
from game.board import copy_board, initialize_board
from game.rules import get_legal_moves, make_move
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


# --- A. Input Validation ---


@pytest.mark.parametrize("invalid_player", [0, 2, -2, None, "BLACK", True, False])
def test_alpha_beta_rejects_invalid_players(invalid_player: object) -> None:
    """Verify alpha_beta() raises ValueError for invalid current_player or maximizing_player."""
    board = initialize_board()
    with pytest.raises(ValueError, match="current_player must be BLACK or WHITE"):
        alpha_beta(board, 1, invalid_player, BLACK, float("-inf"), float("inf"))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="maximizing_player must be BLACK or WHITE"):
        alpha_beta(board, 1, BLACK, invalid_player, float("-inf"), float("inf"))  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_depth", [-1, True, False, 1.5, "1", None])
def test_alpha_beta_rejects_invalid_depth(invalid_depth: object) -> None:
    """Verify alpha_beta() raises ValueError for invalid depth."""
    board = initialize_board()
    with pytest.raises(ValueError, match="depth must be a non-negative integer"):
        alpha_beta(board, invalid_depth, BLACK, BLACK, float("-inf"), float("inf"))  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_bound", [True, False, float("nan"), "0", None])
def test_alpha_beta_rejects_invalid_alpha_and_beta(invalid_bound: object) -> None:
    """Verify alpha_beta() raises ValueError for boolean, NaN, or non-numeric alpha/beta."""
    board = initialize_board()
    with pytest.raises(ValueError, match="alpha must be a non-NaN numeric value"):
        alpha_beta(board, 1, BLACK, BLACK, invalid_bound, float("inf"))  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="beta must be a non-NaN numeric value"):
        alpha_beta(board, 1, BLACK, BLACK, float("-inf"), invalid_bound)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_counter", [[], [0, 1], [True], ["0"], 0, (0,)])
def test_alpha_beta_rejects_invalid_nodes_counter(invalid_counter: object) -> None:
    """Verify alpha_beta() and choose_best_move_with_score() reject invalid nodes_counter."""
    board = initialize_board()
    with pytest.raises(ValueError, match="nodes_counter must be None or a one-item list"):
        alpha_beta(
            board, 1, BLACK, BLACK, float("-inf"), float("inf"), invalid_counter  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="nodes_counter must be None or a one-item list"):
        choose_best_move_with_score(board, BLACK, 1, invalid_counter)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_depth", [0, -1, True, False, 1.5, None])
def test_choose_best_move_with_score_rejects_invalid_depth(invalid_depth: object) -> None:
    """Verify choose_best_move_with_score() raises ValueError for non-positive or invalid depth."""
    board = initialize_board()
    with pytest.raises(ValueError, match="depth must be a positive integer"):
        choose_best_move_with_score(board, BLACK, invalid_depth)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_player", [0, 2, None, "BLACK", True, False])
def test_choose_best_move_and_with_score_reject_invalid_player(invalid_player: object) -> None:
    """Verify choose_best_move_with_score() and choose_best_move() reject invalid players."""
    board = initialize_board()
    with pytest.raises(ValueError, match="player must be BLACK or WHITE"):
        choose_best_move_with_score(board, invalid_player, 1)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="player must be BLACK or WHITE"):
        choose_best_move(board, invalid_player, 1)  # type: ignore[arg-type]


def test_choose_best_move_rejects_invalid_depth_and_counter() -> None:
    """Verify choose_best_move() rejects invalid depth and nodes_counter."""
    board = initialize_board()
    with pytest.raises(ValueError, match="depth must be a positive integer"):
        choose_best_move(board, BLACK, 0)
    with pytest.raises(ValueError, match="nodes_counter must be None or a one-item list"):
        choose_best_move(board, BLACK, 1, [])


# --- B. Return Contracts ---


def test_return_contracts_with_legal_moves_and_no_legal_moves() -> None:
    """Verify return types and values for alpha_beta, choose_best_move_with_score, choose_best_move."""
    board = initialize_board()
    score = alpha_beta(board, 1, BLACK, BLACK, float("-inf"), float("inf"))
    assert isinstance(score, float)

    move_with_score = choose_best_move_with_score(board, BLACK, 1)
    assert isinstance(move_with_score, tuple) and len(move_with_score) == 2
    assert move_with_score[0] in get_legal_moves(board, BLACK)
    assert isinstance(move_with_score[1], float)

    move_only = choose_best_move(board, BLACK, 1)
    assert move_only == move_with_score[0]

    # Terminal / no-legal-moves board
    empty_deadlock = _empty_board()
    empty_deadlock[0][0] = BLACK
    assert choose_best_move_with_score(empty_deadlock, BLACK, 1) == (None, None)
    assert choose_best_move(empty_deadlock, BLACK, 1) is None


# --- C. MAX and MIN Behavior ---


def test_alpha_beta_max_and_min_perspective() -> None:
    """Verify MAX maximizes and MIN minimizes from maximizing_player's perspective."""
    board = _empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[3][5] = WHITE
    board[4][3] = BLACK
    board[4][4] = WHITE

    black_moves = get_legal_moves(board, BLACK)
    expected_max = max(
        evaluate_board(make_move(board, m, BLACK), BLACK) for m in black_moves
    )
    assert alpha_beta(board, 1, BLACK, BLACK, float("-inf"), float("inf")) == expected_max

    white_moves = get_legal_moves(board, WHITE)
    expected_min = min(
        evaluate_board(make_move(board, m, WHITE), BLACK) for m in white_moves
    )
    assert alpha_beta(board, 1, WHITE, BLACK, float("-inf"), float("inf")) == expected_min


# --- D. Minimax Equivalence ---


@pytest.mark.parametrize("depth", [1, 2, 3])
def test_alpha_beta_matches_minimax_on_initial_board(depth: int) -> None:
    """Verify alpha_beta() and choose_best_move_with_score() match minimax() across depths."""
    board = initialize_board()
    ab_score = alpha_beta(board, depth, BLACK, BLACK, float("-inf"), float("inf"))
    mm_score = minimax(board, depth, BLACK, BLACK)
    assert ab_score == mm_score

    ab_move, ab_root_score = choose_best_move_with_score(board, BLACK, depth)
    mm_move = minimax_choose_best_move(board, BLACK, depth)
    assert ab_move == mm_move
    assert ab_root_score == mm_score


def test_alpha_beta_matches_minimax_on_asymmetric_board() -> None:
    """Verify alpha_beta() matches minimax() on an asymmetric mid-opening position."""
    board = _empty_board()
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[3][5] = WHITE
    board[4][3] = BLACK
    board[4][4] = WHITE
    board[0][1] = WHITE
    board[0][2] = BLACK

    for depth in (1, 2, 3):
        assert alpha_beta(board, depth, BLACK, BLACK, float("-inf"), float("inf")) == minimax(
            board, depth, BLACK, BLACK
        )
        assert choose_best_move(board, BLACK, depth) == minimax_choose_best_move(
            board, BLACK, depth
        )


# --- E. Pruning Behavior ---


def test_alpha_beta_pruning_reduces_visited_nodes_compared_to_unpruned_tree() -> None:
    """Verify Alpha-Beta visits fewer nodes at depth 3 than the unpruned Minimax tree."""
    board = initialize_board()
    counter = [0]
    choose_best_move_with_score(board, BLACK, 3, counter)

    # Compute exact unpruned node count for depth 3 from root:
    # 1 root + sum over depth-2, depth-1, depth-0 nodes.
    unpruned_nodes = 1
    for m1 in get_legal_moves(board, BLACK):
        b1 = make_move(board, m1, BLACK)
        unpruned_nodes += 1
        for m2 in get_legal_moves(b1, WHITE):
            b2 = make_move(b1, m2, WHITE)
            unpruned_nodes += 1
            unpruned_nodes += len(get_legal_moves(b2, BLACK))

    assert 0 < counter[0] < unpruned_nodes


# --- F. Node Counting ---


def test_node_counting_on_root_pass_and_terminal_positions() -> None:
    """Verify nodes_counter increments on root, recursive, pass, and terminal calls."""
    # Terminal / no-move root still increments counter by 1
    deadlock = _empty_board()
    deadlock[0][0] = BLACK
    c_term = [0]
    assert choose_best_move_with_score(deadlock, BLACK, 2, c_term) == (None, None)
    assert c_term[0] == 1

    # Depth 0 alpha_beta increments counter by 1
    c_leaf = [0]
    alpha_beta(initialize_board(), 0, BLACK, BLACK, float("-inf"), float("inf"), c_leaf)
    assert c_leaf[0] == 1

    # Pass node: BLACK has no moves, WHITE has 1 move (0, 2)
    pass_board = _empty_board()
    pass_board[0][0] = WHITE
    pass_board[0][1] = BLACK
    c_pass = [0]
    # depth=2: pass_board (1) -> WHITE at depth=1 (1) -> leaf at depth=0 (1) => 3 nodes
    alpha_beta(pass_board, 2, BLACK, BLACK, float("-inf"), float("inf"), c_pass)
    assert c_pass[0] == 3

    # Normal depth-1 root search on initial board: 1 root + 4 depth-0 leaves = 5 nodes
    c_root = [0]
    choose_best_move_with_score(initialize_board(), BLACK, 1, c_root)
    assert c_root[0] == 5

    # Terminal full board in alpha_beta: 1 node
    full = [
        [BLACK if (r + c) % 2 == 0 else WHITE for c in range(BOARD_SIZE)]
        for r in range(BOARD_SIZE)
    ]
    c_full = [0]
    alpha_beta(full, 3, BLACK, BLACK, float("-inf"), float("inf"), c_full)
    assert c_full[0] == 1


def test_choose_best_move_tie_breaking_picks_first_legal_move() -> None:
    """Verify equal-score moves preserve the first move in get_legal_moves() order."""
    board = initialize_board()
    legal_moves = get_legal_moves(board, BLACK)
    assert legal_moves == [(2, 3), (3, 2), (4, 5), (5, 4)]

    move_ws, _ = choose_best_move_with_score(board, BLACK, 1)
    move_only = choose_best_move(board, BLACK, 1)
    assert move_ws == legal_moves[0] == (2, 3)
    assert move_only == legal_moves[0] == (2, 3)


# --- G. Depth, Terminal Positions, and Pass Handling ---


def test_alpha_beta_depth_zero_terminal_and_pass_handling() -> None:
    """Verify depth=0, full board, deadlock board, and forced pass at multiple depths."""
    init = initialize_board()
    assert alpha_beta(init, 0, BLACK, BLACK, float("-inf"), float("inf")) == evaluate_board(
        init, BLACK
    )

    full = [
        [BLACK if (r + c) % 2 == 0 else WHITE for c in range(BOARD_SIZE)]
        for r in range(BOARD_SIZE)
    ]
    assert alpha_beta(full, 3, BLACK, BLACK, float("-inf"), float("inf")) == evaluate_board(
        full, BLACK
    )
    assert choose_best_move_with_score(full, BLACK, 2) == (None, None)

    pass_board = _empty_board()
    pass_board[0][0] = WHITE
    pass_board[0][1] = BLACK
    assert alpha_beta(
        pass_board, 1, BLACK, BLACK, float("-inf"), float("inf")
    ) == evaluate_board(pass_board, BLACK)
    assert alpha_beta(
        pass_board, 2, BLACK, BLACK, float("-inf"), float("inf")
    ) == alpha_beta(pass_board, 1, WHITE, BLACK, float("-inf"), float("inf"))


# --- H. Board Immutability ---


def test_alpha_beta_functions_do_not_modify_input_board() -> None:
    """Verify alpha_beta, choose_best_move_with_score, and choose_best_move leave board intact."""
    board = initialize_board()
    saved = copy_board(board)

    alpha_beta(board, 2, BLACK, BLACK, float("-inf"), float("inf"))
    assert board == saved

    choose_best_move_with_score(board, BLACK, 2)
    assert board == saved

    choose_best_move(board, BLACK, 2)
    assert board == saved
