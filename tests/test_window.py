import os
import threading
from collections.abc import Generator

import pygame
import pytest

from game.player import AIDecision, AIPlayer, HumanPlayer
from game.rules import get_legal_moves
from ui.window import BOARD_ORIGIN, CELL_SIZE, GameWindow
from utils.constants import BLACK, EMPTY, WHITE
from utils.helpers import board_to_pixel


@pytest.fixture(scope="module", autouse=True)
def pygame_headless() -> Generator[None, None, None]:
    """Initialize and clean up Pygame in headless dummy video mode."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    yield
    pygame.quit()


@pytest.fixture
def window() -> GameWindow:
    """Return a fresh GameWindow instance."""
    return GameWindow(width=800, height=600)


# --- Initialization ---


def test_window_initializes_in_menu_state(window: GameWindow) -> None:
    """Verify GameWindow starts on the menu screen without an active game."""
    assert window.screen_state == "menu"
    assert window.running is True
    assert window.game_state is None
    assert window.players == {}


# --- Starting games ---


def test_start_game_human_vs_ai(window: GameWindow) -> None:
    """Verify human_vs_ai creates Human BLACK and AI WHITE."""
    window.start_game("human_vs_ai", "hard")
    assert window.screen_state == "game"
    assert window.game_state is not None
    assert isinstance(window.players[BLACK], HumanPlayer)
    assert isinstance(window.players[WHITE], AIPlayer)
    assert window.players[WHITE].difficulty == "hard"


def test_start_game_human_vs_human(window: GameWindow) -> None:
    """Verify human_vs_human creates Human BLACK and Human WHITE."""
    window.start_game("human_vs_human", "easy")
    assert window.screen_state == "game"
    assert isinstance(window.players[BLACK], HumanPlayer)
    assert isinstance(window.players[WHITE], HumanPlayer)


def test_start_game_ai_vs_ai(window: GameWindow) -> None:
    """Verify ai_vs_ai creates AI BLACK and AI WHITE with selected difficulty."""
    window.start_game("ai_vs_ai", "easy")
    assert window.screen_state == "game"
    assert isinstance(window.players[BLACK], AIPlayer)
    assert isinstance(window.players[WHITE], AIPlayer)
    assert window.players[BLACK].difficulty == "easy"
    assert window.players[WHITE].difficulty == "easy"


# --- Human interaction ---


def test_human_legal_move_updates_game_state(window: GameWindow) -> None:
    """Verify clicking a legal cell applies the move and advances the turn."""
    window.start_game("human_vs_human")
    assert window.game_state is not None
    legal_move = get_legal_moves(window.game_state.board, BLACK)[0]
    px, py = board_to_pixel(legal_move, BOARD_ORIGIN, CELL_SIZE)
    click_pos = (px + CELL_SIZE // 2, py + CELL_SIZE // 2)

    window.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": click_pos, "button": 1})
    )

    assert len(window.game_state.move_history) == 1
    assert window.game_state.move_history[0]["move"] == legal_move
    assert window.game_state.current_player == WHITE


def test_human_illegal_move_and_outside_click_ignored(window: GameWindow) -> None:
    """Verify clicking an illegal cell or outside the board does not mutate state."""
    window.start_game("human_vs_human")
    assert window.game_state is not None

    # Illegal cell (0, 0)
    px, py = board_to_pixel((0, 0), BOARD_ORIGIN, CELL_SIZE)
    window.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": (px + 10, py + 10), "button": 1},
        )
    )
    assert window.game_state.move_history == []

    # Outside board
    window.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": (5, 5), "button": 1})
    )
    assert window.game_state.move_history == []


def test_human_click_ignored_during_ai_turn(window: GameWindow) -> None:
    """Verify human clicks are ignored when the current player is an AIPlayer."""
    window.start_game("ai_vs_ai", "medium")
    assert window.game_state is not None
    legal_move = get_legal_moves(window.game_state.board, BLACK)[0]
    px, py = board_to_pixel(legal_move, BOARD_ORIGIN, CELL_SIZE)

    window.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": (px + 10, py + 10), "button": 1},
        )
    )
    assert window.game_state.move_history == []


# --- Forced pass ---


def test_update_handles_forced_pass(window: GameWindow) -> None:
    """Verify update() calls pass_turn() when current player has no legal moves."""
    window.start_game("human_vs_human")
    assert window.game_state is not None

    # Construct a board where BLACK has no legal moves, but WHITE does
    board = [[EMPTY for _ in range(8)] for _ in range(8)]
    board[0][0] = WHITE
    board[0][1] = BLACK
    # Empty at (0, 2): WHITE can play (0, 2) to flip (0, 1); BLACK has no moves
    window.game_state.board = board
    window.game_state.current_player = BLACK

    window.update()

    assert window.game_state.current_player == WHITE
    assert len(window.game_state.move_history) == 1
    assert window.game_state.move_history[0]["action"] == "pass"

    # Calling update() again should not pass again because WHITE has a legal move
    window.update()
    assert window.game_state.current_player == WHITE
    assert len(window.game_state.move_history) == 1


# --- Buttons & screen transitions ---


def test_restart_and_return_to_menu_buttons(window: GameWindow) -> None:
    """Verify Restart resets GameState and Main Menu returns to menu screen."""
    window.start_game("human_vs_human")
    assert window.game_state is not None
    move = get_legal_moves(window.game_state.board, BLACK)[0]
    window.game_state.play_move(move)
    assert len(window.game_state.move_history) == 1

    # Click Restart
    window.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": window.restart_button.rect.center, "button": 1},
        )
    )
    assert window.game_state.move_history == []
    assert window.screen_state == "game"

    # Click Main Menu
    window.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": window.menu_button.rect.center, "button": 1},
        )
    )
    assert window.screen_state == "menu"


def test_quit_event_stops_window(window: GameWindow) -> None:
    """Verify pygame.QUIT sets running to False."""
    window.handle_event(pygame.event.Event(pygame.QUIT, {}))
    assert window.running is False


# --- Drawing ---


def test_draw_menu_game_and_game_over_without_mutation(window: GameWindow) -> None:
    """Verify draw() renders menu, active game, and game-over without mutating board."""
    window.draw((0, 0))

    window.start_game("human_vs_human")
    assert window.game_state is not None
    snapshot = [row[:] for row in window.game_state.board]
    window.draw((0, 0))
    assert window.game_state.board == snapshot

    # Game-over rendering
    window.game_state.game_over = True
    window.draw((0, 0))
    assert window.game_state.board == snapshot


def test_menu_button_click_starts_game_via_handle_event(window: GameWindow) -> None:
    """Verify clicking a MainMenu mode button transitions GameWindow to game state."""
    mode_btn = window.menu.mode_buttons["human_vs_ai"]
    window.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {"pos": mode_btn.rect.center, "button": 1},
        )
    )
    assert window.screen_state == "game"
    assert window.game_state is not None
    assert isinstance(window.players[BLACK], HumanPlayer)
    assert isinstance(window.players[WHITE], AIPlayer)


def test_start_game_rejects_invalid_mode_without_partial_state(window: GameWindow) -> None:
    """Verify invalid mode raises ValueError and leaves window in menu state."""
    with pytest.raises(ValueError, match="Unsupported game mode"):
        window.start_game("invalid_mode", "medium")
    assert window.screen_state == "menu"
    assert window.game_state is None
    assert window.players == {}


def test_consecutive_forced_passes_end_game_without_extra_passes(window: GameWindow) -> None:
    """Verify update() ends the game when neither player has legal moves."""
    window.start_game("human_vs_human")
    assert window.game_state is not None

    # Only BLACK discs on an otherwise empty board -> neither player has legal moves
    board = [[EMPTY for _ in range(8)] for _ in range(8)]
    board[0][0] = BLACK
    window.game_state.board = board
    window.game_state.current_player = BLACK

    window.update()
    assert window.game_state.game_over is True
    assert len(window.game_state.move_history) == 1
    assert window.game_state.move_history[0]["action"] == "pass"

    # Subsequent update() calls must not add extra passes
    window.update()
    assert len(window.game_state.move_history) == 1


# --- Stage 2B: Background AI worker ---


class _FakeAIPlayer(AIPlayer):
    """Deterministic fake AIPlayer for testing background worker behavior."""

    def __init__(
        self,
        name: str,
        color: int,
        move: tuple[int, int] | None = None,
        exc: Exception | None = None,
        started_event: threading.Event | None = None,
        release_event: threading.Event | None = None,
    ) -> None:
        super().__init__(name=name, color=color, difficulty="easy")
        self._move = move
        self._exc = exc
        self._started_event = started_event
        self._release_event = release_event
        self.call_count = 0

    def get_decision(self, board: list[list[int]]) -> AIDecision:
        self.call_count += 1
        if self._started_event is not None:
            self._started_event.set()
        if self._release_event is not None:
            self._release_event.wait(timeout=2.0)
        if self._exc is not None:
            raise self._exc
        return AIDecision(
            move=self._move,
            score=1.0,
            depth=1,
            nodes_visited=1,
            reason="Fake AI move.",
            factor_breakdown={},
        )


def _wait_for_ai_result(window: GameWindow, timeout: float = 2.0) -> None:
    """Block until ai_result_queue has an item, then put it back for polling."""
    item = window.ai_result_queue.get(timeout=timeout)
    window.ai_result_queue.put(item)


def test_ai_worker_completes_and_applies_move(window: GameWindow) -> None:
    """Verify background AI worker computes a move and main thread applies it."""
    window.start_game("human_vs_ai", "easy")
    assert window.game_state is not None
    # Human plays first
    human_move = get_legal_moves(window.game_state.board, BLACK)[0]
    window.game_state.play_move(human_move)

    ai_move = get_legal_moves(window.game_state.board, WHITE)[0]
    done = threading.Event()
    fake_ai = _FakeAIPlayer("White AI", WHITE, move=ai_move, started_event=done)
    window.players[WHITE] = fake_ai

    window.update()
    assert done.wait(timeout=2.0)
    _wait_for_ai_result(window)

    window.update()
    assert window.ai_thinking is False
    assert window.game_state.move_history[-1]["move"] == ai_move
    assert window.game_state.current_player == BLACK


def test_ai_worker_exception_sets_error_and_prevents_retry_loop(window: GameWindow) -> None:
    """Verify worker exceptions do not crash update() or trigger repeated launches."""
    window.start_game("ai_vs_ai", "easy")
    done = threading.Event()
    fake_ai = _FakeAIPlayer(
        "Black AI", BLACK, exc=RuntimeError("boom"), started_event=done
    )
    window.players[BLACK] = fake_ai

    window.update()
    assert done.wait(timeout=2.0)
    _wait_for_ai_result(window)

    window.update()
    assert window.ai_error == "boom"
    assert window.ai_thinking is False

    # Subsequent update() calls must not launch another worker while ai_error is set
    window.update()
    window.update()
    assert fake_ai.call_count == 1


def test_duplicate_worker_launches_prevented_and_loop_responsive(window: GameWindow) -> None:
    """Verify duplicate workers are not launched and event loop stays responsive."""
    window.start_game("ai_vs_ai", "easy")
    started = threading.Event()
    release = threading.Event()
    assert window.game_state is not None
    ai_move = get_legal_moves(window.game_state.board, BLACK)[0]
    fake_ai = _FakeAIPlayer(
        "Black AI", BLACK, move=ai_move, started_event=started, release_event=release
    )
    window.players[BLACK] = fake_ai

    window.update()
    assert started.wait(timeout=2.0)
    assert window.ai_thinking is True

    # Calling update() again while thinking must not launch a second worker
    window.update()
    assert fake_ai.call_count == 1

    # Event loop / draw remains responsive while AI is thinking
    window.draw((0, 0))
    window.handle_event(pygame.event.Event(pygame.MOUSEMOTION, {"pos": (10, 10), "rel": (0, 0), "buttons": (0, 0, 0)}))

    release.set()
    _wait_for_ai_result(window)
    window.update()
    assert window.game_state.move_history[-1]["move"] == ai_move
    assert window.game_state.current_player == WHITE


def test_stale_result_after_restart_is_discarded(window: GameWindow) -> None:
    """Verify a result from an old session after restart_game() is discarded."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    ai_move = get_legal_moves(window.game_state.board, BLACK)[0]
    old_session = window.game_session_id

    window.restart_game()
    assert window.game_session_id == old_session + 1

    # Inject stale result from old session
    window.ai_result_queue.put(
        (old_session, 1, BLACK, AIDecision(ai_move, 1.0, 1, 1, "stale", {}))
    )
    window.update()
    assert window.game_state.move_history == []


def test_stale_result_after_return_to_menu_is_discarded(window: GameWindow) -> None:
    """Verify a result from an old session after return_to_menu() is discarded."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    ai_move = get_legal_moves(window.game_state.board, BLACK)[0]
    old_session = window.game_session_id

    window.return_to_menu()
    assert window.screen_state == "menu"

    window.ai_result_queue.put(
        (old_session, 1, BLACK, AIDecision(ai_move, 1.0, 1, 1, "stale", {}))
    )
    window.update()
    assert window.game_state.move_history == []


def test_old_worker_result_cannot_clear_newer_worker_thinking_state(window: GameWindow) -> None:
    """Verify an old worker_id result does not clear a newer active worker's state."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    ai_move = get_legal_moves(window.game_state.board, BLACK)[0]

    window.ai_thinking = True
    window.active_worker_id = 2

    # Inject result from worker_id=1 in the same session
    window.ai_result_queue.put(
        (window.game_session_id, 1, BLACK, AIDecision(ai_move, 1.0, 1, 1, "old", {}))
    )
    window._poll_ai_results()

    assert window.ai_thinking is True
    assert window.active_worker_id == 2
    assert window.game_state.move_history == []


def test_illegal_and_wrong_player_ai_results_are_rejected(window: GameWindow) -> None:
    """Verify illegal moves and wrong-player results are not applied."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None

    # Illegal move (0, 0)
    window.ai_thinking = True
    window.active_worker_id = 10
    window.ai_result_queue.put(
        (window.game_session_id, 10, BLACK, AIDecision((0, 0), 1.0, 1, 1, "illegal", {}))
    )
    window._poll_ai_results()
    assert window.game_state.move_history == []

    # Wrong player (WHITE when current_player is BLACK)
    legal_for_black = get_legal_moves(window.game_state.board, BLACK)[0]
    window.ai_thinking = True
    window.active_worker_id = 11
    window.ai_result_queue.put(
        (window.game_session_id, 11, WHITE, AIDecision(legal_for_black, 1.0, 1, 1, "wrong", {}))
    )
    window._poll_ai_results()
    assert window.game_state.move_history == []


def test_human_turn_and_ai_with_no_legal_moves_do_not_launch_worker(window: GameWindow) -> None:
    """Verify no worker is launched on human turns or when AI has no legal moves."""
    window.start_game("human_vs_ai", "easy")
    window.update()
    assert window.ai_thinking is False
    assert window.active_worker_id is None

    # AI turn with no legal moves -> forced pass, no worker launched
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    board = [[EMPTY for _ in range(8)] for _ in range(8)]
    board[0][0] = WHITE
    board[0][1] = BLACK
    window.game_state.board = board
    window.game_state.current_player = BLACK

    window.update()
    assert window.game_state.current_player == WHITE
    assert window.game_state.move_history[0]["action"] == "pass"
    assert window.ai_thinking is False


def test_ai_vs_ai_continues_to_next_ai_turn(window: GameWindow) -> None:
    """Verify AI-vs-AI launches the next AI worker after a valid AI move."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    black_move = get_legal_moves(window.game_state.board, BLACK)[0]
    done_black = threading.Event()
    done_white = threading.Event()

    window.players[BLACK] = _FakeAIPlayer("Black AI", BLACK, move=black_move, started_event=done_black)
    # Pre-configure White AI so it is ready when Black's move is applied
    window.game_state.board  # ensure board exists
    white_ai = _FakeAIPlayer("White AI", WHITE, move=None, started_event=done_white)
    window.players[WHITE] = white_ai

    # Launch Black AI
    window.update()
    assert done_black.wait(timeout=2.0)
    _wait_for_ai_result(window)

    # Apply Black move; update() immediately launches White AI
    # Compute legal move for White after Black's move by setting it on white_ai
    window._poll_ai_results()
    assert window.game_state.current_player == WHITE
    white_move = get_legal_moves(window.game_state.board, WHITE)[0]
    white_ai._move = white_move

    window.update()
    assert done_white.wait(timeout=2.0)
    _wait_for_ai_result(window)

    window._poll_ai_results()
    assert window.game_state.current_player == BLACK
    assert len(window.game_state.move_history) == 2


def test_illegal_ai_move_records_error_and_prevents_retry(window: GameWindow) -> None:
    """Verify an illegal AI move records ai_error and prevents another worker launch."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    done = threading.Event()
    fake_ai = _FakeAIPlayer("Black AI", BLACK, move=(0, 0), started_event=done)
    window.players[BLACK] = fake_ai

    window.update()
    assert done.wait(timeout=2.0)
    _wait_for_ai_result(window)

    window.update()
    assert window.ai_error is not None
    assert window.ai_thinking is False
    assert window.active_worker_id is None
    assert window.game_state.move_history == []

    window.update()
    assert fake_ai.call_count == 1


def test_none_ai_move_with_legal_moves_records_error_and_prevents_retry(
    window: GameWindow,
) -> None:
    """Verify move=None when legal moves exist records ai_error and blocks retries."""
    window.start_game("ai_vs_ai", "easy")
    assert window.game_state is not None
    done = threading.Event()
    fake_ai = _FakeAIPlayer("Black AI", BLACK, move=None, started_event=done)
    window.players[BLACK] = fake_ai

    window.update()
    assert done.wait(timeout=2.0)
    _wait_for_ai_result(window)

    window.update()
    assert window.ai_error is not None
    assert window.ai_thinking is False
    assert window.active_worker_id is None
    assert window.game_state.move_history == []

    window.update()
    assert fake_ai.call_count == 1


def test_thread_start_failure_resets_state_and_records_error(
    window: GameWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify thread.start() failure resets thinking state, records error, and blocks retries."""
    window.start_game("ai_vs_ai", "easy")
    start_calls = 0

    def _failing_start(self: threading.Thread) -> None:
        nonlocal start_calls
        start_calls += 1
        raise RuntimeError("cannot start thread")

    monkeypatch.setattr(threading.Thread, "start", _failing_start)

    window.update()
    assert window.ai_thinking is False
    assert window.active_worker_id is None
    assert window.ai_error == "cannot start thread"
    assert start_calls == 1

    window.update()
    assert start_calls == 1
