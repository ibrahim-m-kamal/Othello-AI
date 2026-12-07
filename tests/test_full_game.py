import pytest

from game.board import copy_board, initialize_board
from game.game_state import GameState
from game.player import AIPlayer, HumanPlayer
from game.rules import get_legal_moves
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def _replay_and_verify_history(final_state: GameState) -> None:
    """Replay move_history from a fresh GameState and verify exact state reconstruction."""
    replay = GameState()
    for entry in final_state.move_history:
        assert entry["player"] == replay.current_player
        if entry["move"] is not None:
            replay.play_move(entry["move"])
        else:
            assert entry.get("action") == "pass"
            replay.pass_turn()

    assert replay.board == final_state.board
    assert replay.current_player == final_state.current_player
    assert replay.consecutive_passes == final_state.consecutive_passes
    assert replay.game_over == final_state.game_over
    assert replay.get_score() == final_state.get_score()
    assert replay.get_winner() == final_state.get_winner()


def test_full_game_ai_vs_ai_medium_vs_easy() -> None:
    """Run a complete AI vs AI game (medium vs easy) and verify full state & history."""
    state = GameState()
    initial_snapshot = copy_board(state.board)
    assert state.board == initialize_board()
    assert state.current_player == BLACK

    black_ai = AIPlayer("Black Medium", BLACK, "medium")
    white_ai = AIPlayer("White Easy", WHITE, "easy")
    players = {BLACK: black_ai, WHITE: white_ai}

    moves_played = 0
    passes = 0
    max_turns = 128

    for _ in range(max_turns):
        if state.game_over:
            break
        expected_player = state.current_player
        legal_moves = get_legal_moves(state.board, expected_player)
        move = players[expected_player].get_move(state.board)

        if move is not None:
            assert move in legal_moves
            state.play_move(move)
            moves_played += 1
        else:
            assert legal_moves == []
            state.pass_turn()
            passes += 1
    else:
        raise AssertionError(f"AI vs AI game did not terminate within {max_turns} turns.")

    assert state.game_over is True
    assert moves_played >= 1
    assert initial_snapshot == initialize_board()

    score = state.get_score()
    assert score["black"] + score["white"] + score["empty"] == 64
    for row in state.board:
        for cell in row:
            assert cell in (EMPTY, BLACK, WHITE)

    winner = state.get_winner()
    if score["black"] > score["white"]:
        assert winner == BLACK
    elif score["white"] > score["black"]:
        assert winner == WHITE
    else:
        assert winner is None

    _replay_and_verify_history(state)


def test_full_game_human_vs_ai_medium() -> None:
    """Run a complete Human vs AI (medium) game with deterministic human move selection."""
    state = GameState()
    human = HumanPlayer("Human", BLACK)
    ai = AIPlayer("White Medium", WHITE, "medium")
    players = {BLACK: human, WHITE: ai}

    moves_played = 0
    passes = 0
    max_turns = 128

    for _ in range(max_turns):
        if state.game_over:
            break
        current_player = state.current_player
        legal_moves = get_legal_moves(state.board, current_player)
        player_obj = players[current_player]

        if player_obj.player_type == "human":
            move = legal_moves[-1] if legal_moves else None
        else:
            move = player_obj.get_move(state.board)

        if move is not None:
            assert move in legal_moves
            state.play_move(move)
            moves_played += 1
        else:
            assert legal_moves == []
            state.pass_turn()
            passes += 1
    else:
        raise AssertionError(f"Human vs AI game did not terminate within {max_turns} turns.")

    assert state.game_over is True
    assert moves_played >= 1

    score = state.get_score()
    assert score["black"] + score["white"] + score["empty"] == 64

    winner = state.get_winner()
    if score["black"] > score["white"]:
        assert winner == BLACK
    elif score["white"] > score["black"]:
        assert winner == WHITE
    else:
        assert winner is None

    _replay_and_verify_history(state)


def test_forced_pass_and_terminal_sequence_blocks_further_actions() -> None:
    """Verify forced pass, winning reply, history entries, and post-terminal guards."""
    state = GameState()
    state.board = _empty_board()
    state.board[0][0] = WHITE
    state.board[0][1] = BLACK
    state.current_player = BLACK

    black_ai = AIPlayer("Black AI", BLACK, "easy")
    white_ai = AIPlayer("White AI", WHITE, "easy")

    assert black_ai.get_move(state.board) is None
    state.pass_turn()
    assert state.current_player == WHITE
    assert state.consecutive_passes == 1
    assert state.game_over is False

    white_move = white_ai.get_move(state.board)
    assert white_move == (0, 2)
    state.play_move(white_move)

    assert state.game_over is True
    assert state.consecutive_passes == 0
    assert state.get_score() == {"black": 0, "white": 3, "empty": 61}
    assert state.get_winner() == WHITE
    assert state.move_history == [
        {"player": BLACK, "move": None, "action": "pass"},
        {"player": WHITE, "move": (0, 2)},
    ]

    with pytest.raises(ValueError, match="game is over"):
        state.play_move((0, 3))
    with pytest.raises(ValueError, match="game is over"):
        state.pass_turn()
