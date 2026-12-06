from dataclasses import dataclass

from ai.alpha_beta import choose_best_move, choose_best_move_with_score
from ai.difficulty import get_search_depth
from ai.evaluation import get_factor_breakdown
from game.rules import make_move
from utils.constants import BLACK, WHITE


@dataclass(frozen=True)
class AIDecision:
    """Represents the result and explanation of one AI decision."""

    move: tuple[int, int] | None
    score: float | None
    depth: int
    nodes_visited: int
    reason: str
    factor_breakdown: dict[str, float]


class Player:
    """Base class representing a player in Othello."""

    def __init__(self, name: str, color: int, player_type: str) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name must be a non-empty string.")
        if not isinstance(color, int) or isinstance(color, bool) or color not in (BLACK, WHITE):
            raise ValueError("color must be BLACK or WHITE.")
        if player_type not in ("human", "ai"):
            raise ValueError("player_type must be 'human' or 'ai'.")

        self.name = name
        self.color = color
        self.player_type = player_type


class HumanPlayer(Player):
    """Represents a human player in Othello."""

    def __init__(self, name: str, color: int) -> None:
        super().__init__(name=name, color=color, player_type="human")


class AIPlayer(Player):
    """Represents an AI player in Othello."""

    def __init__(self, name: str, color: int, difficulty: str = "medium") -> None:
        super().__init__(name=name, color=color, player_type="ai")
        self.depth = get_search_depth(difficulty)
        self.difficulty = difficulty

    def get_move(
        self,
        board: list[list[int]],
        nodes_counter: list[int] | None = None,
    ) -> tuple[int, int] | None:
        """Select and return the best move using Alpha-Beta pruning without mutating board."""
        return choose_best_move(board, self.color, self.depth, nodes_counter)

    def get_decision(self, board: list[list[int]]) -> AIDecision:
        """Select the best move and return an AIDecision with score and explanation."""
        nodes_counter = [0]
        move, score = choose_best_move_with_score(
            board, self.color, self.depth, nodes_counter
        )

        if move is None:
            return AIDecision(
                move=None,
                score=None,
                depth=self.depth,
                nodes_visited=nodes_counter[0],
                reason="No legal moves available; must pass.",
                factor_breakdown={},
            )

        resulting_board = make_move(board, move, self.color)
        factor_breakdown = get_factor_breakdown(resulting_board, self.color)
        reason = _build_decision_reason(factor_breakdown)

        return AIDecision(
            move=move,
            score=score,
            depth=self.depth,
            nodes_visited=nodes_counter[0],
            reason=reason,
            factor_breakdown=factor_breakdown,
        )


_FACTOR_LABELS: dict[str, str] = {
    "corner": "corner control",
    "mobility": "mobility",
    "disc": "disc difference",
    "edge": "edge control",
    "stability": "stability",
}


def _build_decision_reason(factor_breakdown: dict[str, float]) -> str:
    """Build a concise reason from the top 1-2 positive factors of the resulting position."""
    positive_factors = [
        (key, value)
        for key, value in factor_breakdown.items()
        if value > 0
    ]
    positive_factors.sort(key=lambda item: item[1], reverse=True)

    if not positive_factors:
        return "Selected the best available move; no individual heuristic factor shows a positive advantage."

    top_labels = [_FACTOR_LABELS[key] for key, _ in positive_factors[:2]]
    if len(top_labels) == 1:
        return f"Resulting position favors {top_labels[0]}."
    return f"Resulting position favors {top_labels[0]} and {top_labels[1]}."
