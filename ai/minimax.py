from ai.evaluation import evaluate_board
from game.rules import get_legal_moves, make_move
from utils.constants import BLACK, WHITE


def _validate_player(player: int, name: str = "player") -> None:
    """Validate that a player value is BLACK or WHITE (excluding booleans)."""
    if not isinstance(player, int) or isinstance(player, bool) or player not in (BLACK, WHITE):
        raise ValueError(f"{name} must be BLACK or WHITE.")


def _get_opponent(player: int) -> int:
    """Return the opposing player constant."""
    return WHITE if player == BLACK else BLACK


def minimax(
    board: list[list[int]],
    depth: int,
    current_player: int,
    maximizing_player: int,
) -> float:
    """Evaluate a board using Minimax search from maximizing_player's perspective."""
    _validate_player(current_player, "current_player")
    _validate_player(maximizing_player, "maximizing_player")
    if not isinstance(depth, int) or isinstance(depth, bool) or depth < 0:
        raise ValueError("depth must be a non-negative integer.")

    if depth == 0:
        return float(evaluate_board(board, maximizing_player))

    opponent = _get_opponent(current_player)
    legal_moves = get_legal_moves(board, current_player)

    # Handle no legal moves: either game over (neither player can move) or pass turn.
    if not legal_moves:
        opponent_moves = get_legal_moves(board, opponent)
        if not opponent_moves:
            return float(evaluate_board(board, maximizing_player))
        return minimax(board, depth - 1, opponent, maximizing_player)

    if current_player == maximizing_player:
        best_score = float("-inf")
        for move in legal_moves:
            next_board = make_move(board, move, current_player)
            score = minimax(next_board, depth - 1, opponent, maximizing_player)
            if score > best_score:
                best_score = score
        return best_score

    best_score = float("inf")
    for move in legal_moves:
        next_board = make_move(board, move, current_player)
        score = minimax(next_board, depth - 1, opponent, maximizing_player)
        if score < best_score:
            best_score = score
    return best_score


def choose_best_move(
    board: list[list[int]],
    player: int,
    depth: int,
) -> tuple[int, int] | None:
    """Choose the best legal move for player using Minimax search."""
    _validate_player(player, "player")
    if not isinstance(depth, int) or isinstance(depth, bool) or depth <= 0:
        raise ValueError("depth must be a positive integer.")

    legal_moves = get_legal_moves(board, player)
    if not legal_moves:
        return None

    opponent = _get_opponent(player)
    best_move = legal_moves[0]
    best_score = float("-inf")

    for move in legal_moves:
        next_board = make_move(board, move, player)
        score = minimax(next_board, depth - 1, opponent, player)
        # Strict > preserves the first move in get_legal_moves() order on ties.
        if score > best_score:
            best_score = score
            best_move = move

    return best_move
