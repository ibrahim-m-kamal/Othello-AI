import math

from ai.evaluation import evaluate_board
from game.rules import get_legal_moves, make_move
from utils.constants import BLACK, WHITE


def _validate_player(player: int, name: str = "player") -> None:
    """Validate that a player value is BLACK or WHITE (excluding booleans)."""
    if not isinstance(player, int) or isinstance(player, bool) or player not in (BLACK, WHITE):
        raise ValueError(f"{name} must be BLACK or WHITE.")


def _validate_numeric(value: float, name: str) -> None:
    """Validate that a value is an int or float (excluding booleans and NaN)."""
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or (isinstance(value, float) and math.isnan(value))
    ):
        raise ValueError(f"{name} must be a non-NaN numeric value.")


def _validate_nodes_counter(nodes_counter: list[int] | None) -> None:
    """Validate that nodes_counter is None or a single-element list of int (excluding bool)."""
    if nodes_counter is None:
        return
    if (
        not isinstance(nodes_counter, list)
        or len(nodes_counter) != 1
        or not isinstance(nodes_counter[0], int)
        or isinstance(nodes_counter[0], bool)
    ):
        raise ValueError("nodes_counter must be None or a one-item list containing an int.")


def _get_opponent(player: int) -> int:
    """Return the opposing player constant."""
    return WHITE if player == BLACK else BLACK


def alpha_beta(
    board: list[list[int]],
    depth: int,
    current_player: int,
    maximizing_player: int,
    alpha: float,
    beta: float,
    nodes_counter: list[int] | None = None,
) -> float:
    """Evaluate a board using Minimax with Alpha-Beta pruning."""
    _validate_player(current_player, "current_player")
    _validate_player(maximizing_player, "maximizing_player")
    if not isinstance(depth, int) or isinstance(depth, bool) or depth < 0:
        raise ValueError("depth must be a non-negative integer.")
    _validate_numeric(alpha, "alpha")
    _validate_numeric(beta, "beta")
    _validate_nodes_counter(nodes_counter)

    # Count every alpha_beta invocation as one visited search node.
    if nodes_counter is not None:
        nodes_counter[0] += 1

    if depth == 0:
        return float(evaluate_board(board, maximizing_player))

    opponent = _get_opponent(current_player)
    legal_moves = get_legal_moves(board, current_player)

    # Handle no legal moves: either game over (neither player can move) or pass turn.
    if not legal_moves:
        opponent_moves = get_legal_moves(board, opponent)
        if not opponent_moves:
            return float(evaluate_board(board, maximizing_player))
        return alpha_beta(
            board,
            depth - 1,
            opponent,
            maximizing_player,
            alpha,
            beta,
            nodes_counter,
        )

    if current_player == maximizing_player:
        best_score = float("-inf")
        for move in legal_moves:
            next_board = make_move(board, move, current_player)
            score = alpha_beta(
                next_board,
                depth - 1,
                opponent,
                maximizing_player,
                alpha,
                beta,
                nodes_counter,
            )
            if score > best_score:
                best_score = score
            if best_score > alpha:
                alpha = best_score
            if alpha >= beta:
                break
        return float(best_score)

    best_score = float("inf")
    for move in legal_moves:
        next_board = make_move(board, move, current_player)
        score = alpha_beta(
            next_board,
            depth - 1,
            opponent,
            maximizing_player,
            alpha,
            beta,
            nodes_counter,
        )
        if score < best_score:
            best_score = score
        if best_score < beta:
            beta = best_score
        if alpha >= beta:
            break
    return float(best_score)


def choose_best_move_with_score(
    board: list[list[int]],
    player: int,
    depth: int,
    nodes_counter: list[int] | None = None,
) -> tuple[tuple[int, int] | None, float | None]:
    """Choose the best legal move and its Alpha-Beta score from a single search."""
    _validate_player(player, "player")
    if not isinstance(depth, int) or isinstance(depth, bool) or depth <= 0:
        raise ValueError("depth must be a positive integer.")
    _validate_nodes_counter(nodes_counter)

    # Count the root position as one visited node, even if no legal moves exist.
    if nodes_counter is not None:
        nodes_counter[0] += 1

    legal_moves = get_legal_moves(board, player)
    if not legal_moves:
        return None, None

    opponent = _get_opponent(player)
    alpha = float("-inf")
    beta = float("inf")
    best_move = legal_moves[0]
    best_score = float("-inf")

    for move in legal_moves:
        next_board = make_move(board, move, player)
        score = alpha_beta(
            next_board,
            depth - 1,
            opponent,
            player,
            alpha,
            beta,
            nodes_counter,
        )
        # Strict > preserves the first move in get_legal_moves() order on ties.
        if score > best_score:
            best_score = score
            best_move = move
        if best_score > alpha:
            alpha = best_score

    return best_move, float(best_score)


def choose_best_move(
    board: list[list[int]],
    player: int,
    depth: int,
    nodes_counter: list[int] | None = None,
) -> tuple[int, int] | None:
    """Choose the best legal move for player using Alpha-Beta pruning."""
    best_move, _ = choose_best_move_with_score(board, player, depth, nodes_counter)
    return best_move
