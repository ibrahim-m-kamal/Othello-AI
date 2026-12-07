import pytest

from game.board import copy_board, initialize_board
from game.game_state import GameState
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


# --- A. Initialization ---


def test_game_state_initial_attributes_and_score() -> None:
    """Verify GameState initializes with standard board, BLACK turn, and 2-2-60 score."""
    state = GameState()
    assert state.board == initialize_board()
    assert state.current_player == BLACK
    assert state.consecutive_passes == 0
    assert state.move_history == []
    assert state.game_over is False
    assert state.get_score() == {"black": 2, "white": 2, "empty": 60}
    assert state.get_winner() is None


# --- B. Legal Move Execution ---


def test_play_move_updates_board_flips_discs_history_and_score() -> None:
    """Verify legal moves flip discs, switch turns, record history, and update score."""
    state = GameState()
    state.play_move((2, 3))

    assert state.board[2][3] == BLACK
    assert state.board[3][3] == BLACK
    assert state.current_player == WHITE
    assert state.consecutive_passes == 0
    assert state.move_history == [{"player": BLACK, "move": (2, 3)}]
    assert state.game_over is False
    assert state.get_score() == {"black": 4, "white": 1, "empty": 59}

    state.play_move((2, 4))
    assert state.board[2][4] == WHITE
    assert state.board[3][4] == WHITE
    assert state.current_player == BLACK
    assert state.move_history == [
        {"player": BLACK, "move": (2, 3)},
        {"player": WHITE, "move": (2, 4)},
    ]
    assert state.get_score() == {"black": 3, "white": 3, "empty": 58}


# --- C. Invalid Move Safety ---


@pytest.mark.parametrize("bad_move", [(-1, 0), (8, 8), (3, 3), (0, 0)])
def test_invalid_move_raises_value_error_without_mutating_state(
    bad_move: tuple[int, int],
) -> None:
    """Verify out-of-bounds, occupied, and non-capturing moves raise ValueError safely."""
    state = GameState()
    saved_board = copy_board(state.board)
    saved_history = list(state.move_history)

    with pytest.raises(ValueError):
        state.play_move(bad_move)

    assert state.board == saved_board
    assert state.current_player == BLACK
    assert state.consecutive_passes == 0
    assert state.move_history == saved_history
    assert state.game_over is False


# --- D. Forced Pass ---


def test_forced_pass_when_opponent_can_move_keeps_game_active() -> None:
    """Verify pass_turn() switches player, records pass, and keeps game_over False."""
    state = GameState()
    state.board = _empty_board()
    state.board[0][0] = WHITE
    state.board[0][1] = BLACK
    state.current_player = BLACK
    saved_board = copy_board(state.board)

    state.pass_turn()

    assert state.board == saved_board
    assert state.current_player == WHITE
    assert state.consecutive_passes == 1
    assert state.move_history == [{"player": BLACK, "move": None, "action": "pass"}]
    assert state.game_over is False


def test_pass_turn_raises_when_legal_moves_exist() -> None:
    """Verify pass_turn() raises ValueError if current_player has legal moves."""
    state = GameState()
    saved_board = copy_board(state.board)

    with pytest.raises(ValueError, match="legal moves are available"):
        state.pass_turn()

    assert state.board == saved_board
    assert state.current_player == BLACK
    assert state.consecutive_passes == 0
    assert state.move_history == []


# --- E. Game Termination ---


def test_game_ends_on_full_board_and_rejects_further_actions() -> None:
    """Verify full board sets game_over=True and blocks further play_move/pass_turn."""
    state = GameState()
    state.board = [
        [BLACK if (r + c) % 2 == 0 else WHITE for c in range(BOARD_SIZE)]
        for r in range(BOARD_SIZE)
    ]
    assert state.update_game_status() is True
    assert state.game_over is True

    with pytest.raises(ValueError, match="game is over"):
        state.play_move((0, 0))
    with pytest.raises(ValueError, match="game is over"):
        state.pass_turn()


def test_game_ends_after_move_when_neither_player_has_legal_moves() -> None:
    """Verify play_move() sets game_over=True when no legal moves remain for either side."""
    state = GameState()
    state.board = _empty_board()
    state.board[0][0] = BLACK
    state.board[0][1] = WHITE
    state.current_player = BLACK

    state.play_move((0, 2))
    assert state.game_over is True
    assert state.get_score() == {"black": 3, "white": 0, "empty": 61}
    assert state.get_winner() == BLACK


# --- F. Scoring and Winner ---


def test_get_winner_returns_black_white_or_none_for_draw() -> None:
    """Verify get_winner() returns BLACK, WHITE, or None based on disc counts."""
    state = GameState()

    state.board = _empty_board()
    state.board[0][0] = BLACK
    state.board[0][1] = BLACK
    state.board[1][0] = WHITE
    assert state.get_score() == {"black": 2, "white": 1, "empty": 61}
    assert state.get_winner() == BLACK

    state.board[1][1] = WHITE
    state.board[1][2] = WHITE
    assert state.get_score() == {"black": 2, "white": 3, "empty": 59}
    assert state.get_winner() == WHITE

    state.board[0][2] = BLACK
    assert state.get_score() == {"black": 3, "white": 3, "empty": 58}
    assert state.get_winner() is None


# --- G. State Safety & Reset ---


def test_repeated_queries_do_not_mutate_state_and_reset_restores_initial_state() -> None:
    """Verify get_score/get_winner/is_game_over are pure and reset() restores fresh state."""
    state = GameState()
    state.play_move((2, 3))
    saved_board = copy_board(state.board)

    _ = state.get_score()
    _ = state.get_winner()
    _ = state.is_game_over()
    assert state.board == saved_board
    assert state.current_player == WHITE

    state.reset()
    assert state.board == initialize_board()
    assert state.current_player == BLACK
    assert state.consecutive_passes == 0
    assert state.move_history == []
    assert state.game_over is False
