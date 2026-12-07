import pytest

from ai.alpha_beta import choose_best_move_with_score
from ai.difficulty import get_search_depth
from ai.evaluation import get_factor_breakdown
from game.board import copy_board, initialize_board
from game.player import AIDecision, AIPlayer, HumanPlayer, Player
from game.rules import get_legal_moves, make_move
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


# --- A. Construction and Configuration ---


def test_player_human_and_ai_valid_construction() -> None:
    """Verify valid Player, HumanPlayer, and AIPlayer construction and defaults."""
    base = Player("Base", BLACK, "human")
    assert base.name == "Base"
    assert base.color == BLACK
    assert base.player_type == "human"

    human = HumanPlayer("Alice", WHITE)
    assert human.name == "Alice"
    assert human.color == WHITE
    assert human.player_type == "human"

    ai_default = AIPlayer("Bot", BLACK)
    assert ai_default.name == "Bot"
    assert ai_default.color == BLACK
    assert ai_default.player_type == "ai"
    assert ai_default.difficulty == "medium"
    assert ai_default.depth == get_search_depth("medium") == 3


@pytest.mark.parametrize(
    ("difficulty", "expected_depth"),
    [("easy", 1), ("medium", 3), ("hard", 5)],
)
def test_ai_player_difficulty_maps_to_search_depth(
    difficulty: str, expected_depth: int
) -> None:
    """Verify AIPlayer sets self.depth from get_search_depth(difficulty)."""
    ai = AIPlayer("Bot", BLACK, difficulty)
    assert ai.difficulty == difficulty
    assert ai.depth == expected_depth


@pytest.mark.parametrize("bad_name", ["", "   ", None, 123])
def test_player_rejects_invalid_name(bad_name: object) -> None:
    """Verify Player rejects empty, whitespace-only, or non-string names."""
    with pytest.raises(ValueError, match="name must be a non-empty string"):
        Player(bad_name, BLACK, "human")  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_color", [0, 2, -2, None, "BLACK", True, False])
def test_player_rejects_invalid_color(bad_color: object) -> None:
    """Verify Player, HumanPlayer, and AIPlayer reject invalid colors."""
    with pytest.raises(ValueError, match="color must be BLACK or WHITE"):
        Player("P", bad_color, "human")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="color must be BLACK or WHITE"):
        HumanPlayer("H", bad_color)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="color must be BLACK or WHITE"):
        AIPlayer("A", bad_color)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_type", ["bot", "AI", "", None, 1])
def test_player_rejects_invalid_player_type(bad_type: object) -> None:
    """Verify Player rejects player_type values other than 'human' or 'ai'."""
    with pytest.raises(ValueError, match="player_type must be 'human' or 'ai'"):
        Player("P", BLACK, bad_type)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_difficulty", ["expert", "Easy", "", None, 3])
def test_ai_player_rejects_invalid_difficulty(bad_difficulty: object) -> None:
    """Verify AIPlayer propagates ValueError for invalid difficulty."""
    with pytest.raises(ValueError, match="difficulty must be one of"):
        AIPlayer("Bot", BLACK, bad_difficulty)  # type: ignore[arg-type]


# --- B. AIDecision Contract & C. get_decision() ---


def test_ai_player_get_decision_on_initial_board_for_black_and_white() -> None:
    """Verify AIDecision fields, legality, score, and breakdown on initial board."""
    board = initialize_board()
    for color in (BLACK, WHITE):
        ai = AIPlayer("Bot", color, "easy")
        decision = ai.get_decision(board)

        assert isinstance(decision, AIDecision)
        assert decision.move in get_legal_moves(board, color)
        assert isinstance(decision.score, float)
        assert decision.depth == 1
        assert decision.nodes_visited > 1
        assert isinstance(decision.reason, str) and len(decision.reason) > 0
        assert set(decision.factor_breakdown.keys()) == {
            "corner",
            "mobility",
            "disc",
            "edge",
            "stability",
        }

        expected_move, expected_score = choose_best_move_with_score(board, color, 1)
        assert decision.move == expected_move
        assert decision.score == expected_score

        resulting = make_move(board, decision.move, color)
        assert decision.factor_breakdown == get_factor_breakdown(resulting, color)


@pytest.mark.parametrize("difficulty", ["easy", "medium", "hard"])
def test_ai_player_get_decision_across_all_difficulties(difficulty: str) -> None:
    """Verify get_decision() works for easy, medium, and hard difficulties."""
    board = initialize_board()
    ai = AIPlayer("Bot", BLACK, difficulty)
    decision = ai.get_decision(board)

    assert decision.move in get_legal_moves(board, BLACK)
    assert decision.depth == get_search_depth(difficulty)
    assert isinstance(decision.score, float)
    assert decision.nodes_visited >= 1


def test_ai_player_get_move_matches_get_decision_move_and_counts_nodes() -> None:
    """Verify get_move() returns the same move as get_decision() and updates nodes_counter."""
    board = initialize_board()
    ai = AIPlayer("Bot", BLACK, "easy")
    counter = [0]
    move = ai.get_move(board, counter)
    decision = ai.get_decision(board)

    assert move == decision.move
    assert counter[0] == decision.nodes_visited


# --- D. No-Legal-Move Handling ---


def test_ai_player_get_decision_when_forced_to_pass_but_opponent_can_move() -> None:
    """Verify get_decision() returns pass AIDecision when current player has no legal moves."""
    board = _empty_board()
    board[0][0] = WHITE
    board[0][1] = BLACK

    ai_black = AIPlayer("Black AI", BLACK, "medium")
    decision = ai_black.get_decision(board)

    assert decision.move is None
    assert decision.score is None
    assert decision.depth == 3
    assert decision.nodes_visited == 1
    assert decision.reason == "No legal moves available; must pass."
    assert decision.factor_breakdown == {}


def test_ai_player_get_decision_when_neither_player_has_legal_moves() -> None:
    """Verify get_decision() returns pass AIDecision on a terminal deadlock board."""
    board = _empty_board()
    board[0][0] = BLACK
    board[0][1] = BLACK

    ai_black = AIPlayer("Black AI", BLACK, "easy")
    decision = ai_black.get_decision(board)

    assert decision.move is None
    assert decision.score is None
    assert decision.nodes_visited == 1
    assert decision.factor_breakdown == {}


# --- E. Board Immutability & Deterministic Tie-Breaking ---


def test_ai_player_get_move_and_get_decision_do_not_mutate_board() -> None:
    """Verify get_move() and get_decision() leave the input board unchanged."""
    board = initialize_board()
    saved = copy_board(board)
    ai = AIPlayer("Bot", BLACK, "easy")

    ai.get_move(board)
    assert board == saved

    ai.get_decision(board)
    assert board == saved


def test_ai_player_tie_breaking_picks_first_legal_move() -> None:
    """Verify AIPlayer selects the first legal move when all opening moves tie at depth 1."""
    board = initialize_board()
    ai = AIPlayer("Bot", BLACK, "easy")
    legal_moves = get_legal_moves(board, BLACK)

    assert ai.get_move(board) == legal_moves[0] == (2, 3)
    assert ai.get_decision(board).move == legal_moves[0] == (2, 3)
