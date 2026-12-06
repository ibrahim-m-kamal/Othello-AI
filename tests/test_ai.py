from game.game_state import GameState
from game.player import AIPlayer, HumanPlayer
from game.rules import get_legal_moves
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def test_ai_vs_ai_full_game_easy() -> None:
    """Run a complete AI vs AI game (easy vs easy) and verify GameState consistency."""
    state = GameState()
    black_ai = AIPlayer("Black AI", BLACK, "easy")
    white_ai = AIPlayer("White AI", WHITE, "easy")
    players = {BLACK: black_ai, WHITE: white_ai}

    moves_played = 0
    passes = 0
    max_iterations = 128

    for _ in range(max_iterations):
        if state.game_over:
            break
        current_ai = players[state.current_player]
        legal_moves = get_legal_moves(state.board, state.current_player)
        move = current_ai.get_move(state.board)
        if move is not None:
            assert move in legal_moves, (
                f"AI selected illegal move {move} for player {state.current_player}."
            )
            state.play_move(move)
            moves_played += 1
        else:
            assert not legal_moves, (
                f"AI passed when legal moves {legal_moves} were available."
            )
            state.pass_turn()
            passes += 1
    else:
        raise AssertionError(
            f"Game did not finish within {max_iterations} iterations."
        )

    assert state.game_over is True
    assert moves_played >= 1

    history_moves = sum(1 for entry in state.move_history if entry["move"] is not None)
    history_passes = sum(1 for entry in state.move_history if entry["move"] is None)
    assert moves_played == history_moves
    assert passes == history_passes

    score = state.get_score()
    assert score["black"] + score["white"] + score["empty"] == 64

    winner = state.get_winner()
    if score["black"] > score["white"]:
        assert winner == BLACK
    elif score["white"] > score["black"]:
        assert winner == WHITE
    else:
        assert winner is None

    valid_values = {EMPTY, BLACK, WHITE}
    for row in state.board:
        for cell in row:
            assert cell in valid_values


def test_human_vs_ai_full_game_easy() -> None:
    """Run a complete Human vs AI game (BLACK human vs WHITE easy AI) and verify consistency."""
    state = GameState()
    human_player = HumanPlayer("Human", BLACK)
    ai_player = AIPlayer("White AI", WHITE, "easy")

    assert human_player.color == BLACK
    assert ai_player.color == WHITE
    assert human_player.player_type == "human"
    assert ai_player.player_type == "ai"

    players = {BLACK: human_player, WHITE: ai_player}
    moves_played = 0
    passes = 0
    max_iterations = 128

    for _ in range(max_iterations):
        if state.game_over:
            break
        current_player_obj = players[state.current_player]
        legal_moves = get_legal_moves(state.board, state.current_player)

        if current_player_obj.player_type == "human":
            move = legal_moves[0] if legal_moves else None
        else:
            move = current_player_obj.get_move(state.board)

        if move is not None:
            assert move in legal_moves, (
                f"Player selected illegal move {move} for {state.current_player}."
            )
            state.play_move(move)
            moves_played += 1
        else:
            assert not legal_moves, (
                f"Player passed when legal moves {legal_moves} were available."
            )
            state.pass_turn()
            passes += 1
    else:
        raise AssertionError(
            f"Human vs AI game did not finish within {max_iterations} iterations."
        )

    assert state.game_over is True
    assert moves_played >= 1

    history_moves = sum(1 for entry in state.move_history if entry["move"] is not None)
    history_passes = sum(1 for entry in state.move_history if entry["move"] is None)
    assert moves_played == history_moves
    assert passes == history_passes

    score = state.get_score()
    assert score["black"] + score["white"] + score["empty"] == 64

    winner = state.get_winner()
    if score["black"] > score["white"]:
        assert winner == BLACK
    elif score["white"] > score["black"]:
        assert winner == WHITE
    else:
        assert winner is None

    valid_values = {EMPTY, BLACK, WHITE}
    for row in state.board:
        for cell in row:
            assert cell in valid_values


def test_ai_passes_and_opponent_continues_game() -> None:
    """Verify AI returns None when forced to pass and opponent continues the game."""
    state = GameState()
    state.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    state.board[0][0] = WHITE
    state.board[0][1] = BLACK
    state.current_player = BLACK

    black_ai = AIPlayer("Black AI", BLACK, "easy")
    white_ai = AIPlayer("White AI", WHITE, "easy")

    assert get_legal_moves(state.board, BLACK) == []
    assert get_legal_moves(state.board, WHITE) == [(0, 2)]

    black_move = black_ai.get_move(state.board)
    assert black_move is None

    state.pass_turn()
    assert state.current_player == WHITE
    assert state.consecutive_passes == 1
    assert state.game_over is False

    white_legal_moves = get_legal_moves(state.board, WHITE)
    white_move = white_ai.get_move(state.board)
    assert white_move == (0, 2)
    assert white_move in white_legal_moves

    state.play_move(white_move)
    assert state.current_player == BLACK
    assert state.consecutive_passes == 0
    assert state.game_over is True
    assert state.board[0][0] == WHITE
    assert state.board[0][1] == WHITE
    assert state.board[0][2] == WHITE

    score = state.get_score()
    assert score["black"] == 0
    assert score["white"] == 3
