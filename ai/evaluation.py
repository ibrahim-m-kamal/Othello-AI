from game.rules import get_legal_moves
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE

PHASE_WEIGHTS: dict[str, dict[str, int]] = {
    "opening": {
        "corner": 25,
        "mobility": 15,
        "disc": 1,
        "edge": 5,
        "stability": 10,
    },
    "middlegame": {
        "corner": 25,
        "mobility": 10,
        "disc": 2,
        "edge": 5,
        "stability": 10,
    },
    "endgame": {
        "corner": 25,
        "mobility": 5,
        "disc": 15,
        "edge": 5,
        "stability": 15,
    },
}

CORNERS: tuple[tuple[int, int], ...] = (
    (0, 0),
    (0, BOARD_SIZE - 1),
    (BOARD_SIZE - 1, 0),
    (BOARD_SIZE - 1, BOARD_SIZE - 1),
)

# Conservative penalties applied only when the associated corner is EMPTY.
X_SQUARE_PENALTY = 0.5
C_SQUARE_PENALTY = 0.25

# Mapping from each corner to its (x_square, (c_square_1, c_square_2)).
CORNER_ADJACENTS: dict[
    tuple[int, int], tuple[tuple[int, int], tuple[tuple[int, int], tuple[int, int]]]
] = {
    (0, 0): ((1, 1), ((0, 1), (1, 0))),
    (0, BOARD_SIZE - 1): ((1, BOARD_SIZE - 2), ((0, BOARD_SIZE - 2), (1, BOARD_SIZE - 1))),
    (BOARD_SIZE - 1, 0): ((BOARD_SIZE - 2, 1), ((BOARD_SIZE - 2, 0), (BOARD_SIZE - 1, 1))),
    (BOARD_SIZE - 1, BOARD_SIZE - 1): (
        (BOARD_SIZE - 2, BOARD_SIZE - 2),
        ((BOARD_SIZE - 2, BOARD_SIZE - 1), (BOARD_SIZE - 1, BOARD_SIZE - 2)),
    ),
}


def _validate_player(player: int) -> None:
    """Validate that player is BLACK or WHITE (excluding booleans)."""
    if not isinstance(player, int) or isinstance(player, bool) or player not in (BLACK, WHITE):
        raise ValueError("player must be BLACK or WHITE.")


def _get_opponent(player: int) -> int:
    """Return the opposing player constant."""
    return WHITE if player == BLACK else BLACK


def get_game_phase(board: list[list[int]]) -> str:
    """Determine the game phase ('opening', 'middlegame', or 'endgame') from occupied cells."""
    occupied = sum(
        1
        for row in board
        for cell in row
        if cell != EMPTY
    )
    if occupied <= 20:
        return "opening"
    if occupied <= 48:
        return "middlegame"
    return "endgame"


def calculate_corner_score(board: list[list[int]], player: int) -> float:
    """Return the symmetric corner/positional control score.

    Counts occupied corners (+1 / -1) and applies conservative X-square (-0.5)
    and C-square (-0.25) penalties only when the adjacent corner is EMPTY.
    """
    _validate_player(player)
    opponent = _get_opponent(player)

    score = 0.0
    for corner, (x_sq, c_squares) in CORNER_ADJACENTS.items():
        cr, cc = corner
        corner_val = board[cr][cc]
        if corner_val == player:
            score += 1.0
        elif corner_val == opponent:
            score -= 1.0
        else:
            # Corner is EMPTY: penalize X-square and C-squares symmetrically.
            xr, xc = x_sq
            if board[xr][xc] == player:
                score -= X_SQUARE_PENALTY
            elif board[xr][xc] == opponent:
                score += X_SQUARE_PENALTY

            for r, c in c_squares:
                if board[r][c] == player:
                    score -= C_SQUARE_PENALTY
                elif board[r][c] == opponent:
                    score += C_SQUARE_PENALTY

    return score


def calculate_mobility_score(board: list[list[int]], player: int) -> float:
    """Return the symmetric mobility score (legal moves for player minus opponent)."""
    _validate_player(player)
    opponent = _get_opponent(player)

    player_moves = len(get_legal_moves(board, player))
    opponent_moves = len(get_legal_moves(board, opponent))
    return float(player_moves - opponent_moves)


def calculate_disc_difference(board: list[list[int]], player: int) -> float:
    """Return the symmetric disc count difference (player discs minus opponent discs)."""
    _validate_player(player)
    opponent = _get_opponent(player)

    player_discs = 0
    opponent_discs = 0
    for row in board:
        for cell in row:
            if cell == player:
                player_discs += 1
            elif cell == opponent:
                opponent_discs += 1

    return float(player_discs - opponent_discs)


def calculate_edge_score(board: list[list[int]], player: int) -> float:
    """Return the symmetric non-corner edge control score."""
    _validate_player(player)
    opponent = _get_opponent(player)

    player_edges = 0
    opponent_edges = 0
    last = BOARD_SIZE - 1

    # Top and bottom edges (excluding corners)
    for col in range(1, last):
        for row in (0, last):
            if board[row][col] == player:
                player_edges += 1
            elif board[row][col] == opponent:
                opponent_edges += 1

    # Left and right edges (excluding corners)
    for row in range(1, last):
        for col in (0, last):
            if board[row][col] == player:
                player_edges += 1
            elif board[row][col] == opponent:
                opponent_edges += 1

    return float(player_edges - opponent_edges)


def _player_stability(board: list[list[int]], color: int) -> float:
    """Estimate moderate stability for a single color.

    This is a conservative heuristic estimate, not a mathematically complete
    stable-disc detector: corners receive 1.0, and contiguous edge discs
    anchored to a corner of the same color receive 0.5 (deduplicated via a set).
    Mere adjacency to a stable disc is not assumed to guarantee stability.
    """
    last = BOARD_SIZE - 1
    stable_edges: set[tuple[int, int]] = set()
    score = 0.0

    for r, c in CORNERS:
        if board[r][c] != color:
            continue
        score += 1.0

        # Walk horizontally from the corner along the edge
        dc = 1 if c == 0 else -1
        col = c + dc
        while 0 < col < last and board[r][col] == color:
            stable_edges.add((r, col))
            col += dc

        # Walk vertically from the corner along the edge
        dr = 1 if r == 0 else -1
        row = r + dr
        while 0 < row < last and board[row][c] == color:
            stable_edges.add((row, c))
            row += dr

    score += 0.5 * len(stable_edges)
    return score


def calculate_stability_score(board: list[list[int]], player: int) -> float:
    """Return the symmetric moderate stability score."""
    _validate_player(player)
    opponent = _get_opponent(player)
    return float(_player_stability(board, player) - _player_stability(board, opponent))


def get_factor_breakdown(
    board: list[list[int]],
    player: int,
) -> dict[str, float]:
    """Return each evaluation factor's weighted contribution from player's perspective."""
    _validate_player(player)
    phase = get_game_phase(board)
    weights = PHASE_WEIGHTS[phase]

    return {
        "corner": float(weights["corner"] * calculate_corner_score(board, player)),
        "mobility": float(weights["mobility"] * calculate_mobility_score(board, player)),
        "disc": float(weights["disc"] * calculate_disc_difference(board, player)),
        "edge": float(weights["edge"] * calculate_edge_score(board, player)),
        "stability": float(weights["stability"] * calculate_stability_score(board, player)),
    }


def evaluate_board(board: list[list[int]], player: int) -> float:
    """Evaluate the board from the perspective of player using phase-dependent weights."""
    return float(sum(get_factor_breakdown(board, player).values()))
