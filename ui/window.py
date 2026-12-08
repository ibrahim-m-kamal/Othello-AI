import queue
import threading

import pygame

from game.board import copy_board
from game.game_state import GameState
from game.player import AIDecision, AIPlayer, HumanPlayer, Player
from game.rules import get_legal_moves
from ui.board_renderer import BoardRenderer
from ui.components import Button
from ui.menu import MainMenu
from utils.constants import BLACK, WHITE
from utils.helpers import format_player_name, pixel_to_board

BOARD_ORIGIN: tuple[int, int] = (40, 80)
CELL_SIZE: int = 56
MIN_WINDOW_WIDTH: int = 760
MIN_WINDOW_HEIGHT: int = 560

WINDOW_BG_COLOR: tuple[int, int, int] = (24, 48, 32)
TEXT_COLOR: tuple[int, int, int] = (245, 245, 245)
SUBTEXT_COLOR: tuple[int, int, int] = (200, 220, 200)
ERROR_TEXT_COLOR: tuple[int, int, int] = (255, 110, 110)
BUTTON_BG_COLOR: tuple[int, int, int] = (60, 90, 70)
BUTTON_HOVER_COLOR: tuple[int, int, int] = (85, 125, 95)


def _ai_worker(
    ai_player: AIPlayer,
    board_snapshot: list[list[int]],
    session_id: int,
    worker_id: int,
    expected_player: int,
    result_queue: queue.Queue[tuple[int, int, int, AIDecision | Exception]],
) -> None:
    """Compute an AI decision on a board snapshot and post the result or exception."""
    try:
        decision = ai_player.get_decision(board_snapshot)
        result_queue.put((session_id, worker_id, expected_player, decision))
    except Exception as exc:
        result_queue.put((session_id, worker_id, expected_player, exc))


class GameWindow:
    """Main Pygame application window managing menu and game screens."""

    def __init__(self, width: int = 800, height: int = 600) -> None:
        if (
            isinstance(width, bool)
            or not isinstance(width, int)
            or width < MIN_WINDOW_WIDTH
        ):
            raise ValueError(
                f"width must be an integer >= {MIN_WINDOW_WIDTH}."
            )
        if (
            isinstance(height, bool)
            or not isinstance(height, int)
            or height < MIN_WINDOW_HEIGHT
        ):
            raise ValueError(
                f"height must be an integer >= {MIN_WINDOW_HEIGHT}."
            )

        self.width: int = width
        self.height: int = height
        self.screen: pygame.Surface = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Othello AI")
        self.clock: pygame.time.Clock = pygame.time.Clock()

        self.screen_state: str = "menu"
        self.running: bool = True

        self.menu: MainMenu = MainMenu(width=width, height=height)
        self.board_renderer: BoardRenderer = BoardRenderer(BOARD_ORIGIN, CELL_SIZE)

        self.title_font: pygame.font.Font = pygame.font.Font(None, 40)
        self.info_font: pygame.font.Font = pygame.font.Font(None, 28)
        self.button_font: pygame.font.Font = pygame.font.Font(None, 28)

        panel_x = 530
        self.restart_button: Button = Button(
            pygame.Rect(panel_x, 420, 210, 44),
            "Restart",
            self.button_font,
            bg_color=BUTTON_BG_COLOR,
            hover_color=BUTTON_HOVER_COLOR,
        )
        self.menu_button: Button = Button(
            pygame.Rect(panel_x, 480, 210, 44),
            "Main Menu",
            self.button_font,
            bg_color=BUTTON_BG_COLOR,
            hover_color=BUTTON_HOVER_COLOR,
        )

        self.game_state: GameState | None = None
        self.players: dict[int, Player] = {}
        self.current_mode: str | None = None
        self.current_difficulty: str = "medium"

        self.game_session_id: int = 0
        self.ai_thinking: bool = False
        self.ai_result_queue: queue.Queue[
            tuple[int, int, int, AIDecision | Exception]
        ] = queue.Queue()
        self.ai_error: str | None = None
        self._next_worker_id: int = 0
        self.active_worker_id: int | None = None

    def _invalidate_ai_worker(self) -> None:
        """Invalidate any in-flight AI worker and reset AI status for a new session."""
        self.game_session_id += 1
        self.ai_thinking = False
        self.active_worker_id = None
        self.ai_error = None

    def start_game(self, mode: str, difficulty: str = "medium") -> None:
        """Initialize a new GameState and players for the selected mode and difficulty."""
        if mode == "human_vs_ai":
            players: dict[int, Player] = {
                BLACK: HumanPlayer("Black", BLACK),
                WHITE: AIPlayer("White AI", WHITE, difficulty=difficulty),
            }
        elif mode == "human_vs_human":
            players = {
                BLACK: HumanPlayer("Black", BLACK),
                WHITE: HumanPlayer("White", WHITE),
            }
        elif mode == "ai_vs_ai":
            players = {
                BLACK: AIPlayer("Black AI", BLACK, difficulty=difficulty),
                WHITE: AIPlayer("White AI", WHITE, difficulty=difficulty),
            }
        else:
            raise ValueError(f"Unsupported game mode: {mode!r}")

        self._invalidate_ai_worker()
        self.game_state = GameState()
        self.players = players
        self.current_mode = mode
        self.current_difficulty = difficulty
        self.screen_state = "game"

    def restart_game(self) -> None:
        """Reset the current GameState for a fresh match."""
        self._invalidate_ai_worker()
        if self.game_state is not None:
            self.game_state.reset()

    def return_to_menu(self) -> None:
        """Return to the main menu screen."""
        self._invalidate_ai_worker()
        self.screen_state = "menu"

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a single Pygame event for the active screen."""
        if event.type == pygame.QUIT:
            self.running = False
            return

        if self.screen_state == "menu":
            action = self.menu.handle_event(event)
            if action is None:
                return
            if action["action"] == "start_game":
                self.start_game(action["mode"], action["difficulty"])
            elif action["action"] == "quit":
                self.running = False
            return

        if self.screen_state == "game":
            if self.restart_button.is_clicked(event):
                self.restart_game()
                return
            if self.menu_button.is_clicked(event):
                self.return_to_menu()
                return

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.game_state is not None
                and not self.game_state.game_over
            ):
                current_player = self.players.get(self.game_state.current_player)
                if isinstance(current_player, HumanPlayer):
                    cell = pixel_to_board(event.pos, BOARD_ORIGIN, CELL_SIZE)
                    if cell is not None:
                        legal_moves = get_legal_moves(
                            self.game_state.board, self.game_state.current_player
                        )
                        if cell in legal_moves:
                            self.game_state.play_move(cell)

    def _poll_ai_results(self) -> None:
        """Drain and process completed AI worker results on the main thread."""
        while True:
            try:
                session_id, worker_id, expected_player, payload = (
                    self.ai_result_queue.get_nowait()
                )
            except queue.Empty:
                break

            if session_id != self.game_session_id or worker_id != self.active_worker_id:
                continue

            self.ai_thinking = False
            self.active_worker_id = None

            if isinstance(payload, Exception):
                self.ai_error = str(payload) or type(payload).__name__
                continue

            if (
                self.screen_state != "game"
                or self.game_state is None
                or self.game_state.game_over
                or self.game_state.current_player != expected_player
            ):
                continue

            player = self.players.get(expected_player)
            if not isinstance(player, AIPlayer):
                continue

            legal_moves = get_legal_moves(self.game_state.board, expected_player)
            if payload.move is None:
                if legal_moves:
                    self.ai_error = "AI returned no move while legal moves exist."
                continue

            if payload.move not in legal_moves:
                self.ai_error = f"AI returned illegal move: {payload.move}."
                continue

            self.game_state.play_move(payload.move)

    def update(self) -> None:
        """Advance game state, polling AI results and launching AI workers."""
        self._poll_ai_results()

        if self.screen_state != "game" or self.game_state is None:
            return
        if self.game_state.game_over:
            return

        legal_moves = get_legal_moves(
            self.game_state.board, self.game_state.current_player
        )
        if not legal_moves:
            self.game_state.pass_turn()
            return

        if self.ai_thinking or self.ai_error is not None:
            return

        current_player = self.players.get(self.game_state.current_player)
        if not isinstance(current_player, AIPlayer):
            return

        session_id = self.game_session_id
        self._next_worker_id += 1
        worker_id = self._next_worker_id
        expected_player = self.game_state.current_player
        board_snapshot = copy_board(self.game_state.board)

        self.active_worker_id = worker_id
        self.ai_thinking = True

        try:
            thread = threading.Thread(
                target=_ai_worker,
                args=(
                    current_player,
                    board_snapshot,
                    session_id,
                    worker_id,
                    expected_player,
                    self.ai_result_queue,
                ),
                daemon=True,
            )
            thread.start()
        except Exception as exc:
            self.ai_thinking = False
            self.active_worker_id = None
            self.ai_error = str(exc) or type(exc).__name__

    def draw(self, mouse_pos: tuple[int, int] | None = None) -> None:
        """Render the active screen onto self.screen."""
        if mouse_pos is None:
            mouse_pos = pygame.mouse.get_pos()

        if self.screen_state == "menu":
            self.menu.draw(self.screen, mouse_pos)
            return

        self.screen.fill(WINDOW_BG_COLOR)
        if self.game_state is None:
            return

        legal_moves = get_legal_moves(
            self.game_state.board, self.game_state.current_player
        )
        last_move = (
            self.game_state.move_history[-1]["move"]
            if self.game_state.move_history
            else None
        )
        self.board_renderer.draw(
            self.screen,
            self.game_state.board,
            legal_moves=legal_moves,
            last_move=last_move,
        )

        self._draw_side_panel(mouse_pos)

    def _draw_side_panel(self, mouse_pos: tuple[int, int]) -> None:
        """Draw scores, turn/game-over status, and action buttons."""
        assert self.game_state is not None
        panel_x = 530

        title_surf = self.title_font.render("Othello AI", True, TEXT_COLOR)
        self.screen.blit(title_surf, (panel_x, 80))

        score = self.game_state.get_score()
        lines = [
            f"Black: {score['black']}",
            f"White: {score['white']}",
            f"Empty: {score['empty']}",
        ]
        for idx, text in enumerate(lines):
            surf = self.info_font.render(text, True, SUBTEXT_COLOR)
            self.screen.blit(surf, (panel_x, 140 + idx * 32))

        if self.game_state.game_over:
            winner = self.game_state.get_winner()
            winner_name = format_player_name(winner)
            status_text = "Game Over: Draw" if winner is None else f"Winner: {winner_name}"
        else:
            turn_name = format_player_name(self.game_state.current_player)
            status_text = f"Turn: {turn_name}"

        status_surf = self.info_font.render(status_text, True, TEXT_COLOR)
        self.screen.blit(status_surf, (panel_x, 260))

        if self.ai_error is not None:
            err_surf = self.info_font.render(
                "AI Error: Move failed.", True, ERROR_TEXT_COLOR
            )
            hint_surf = self.info_font.render(
                "Restart or Main Menu.", True, SUBTEXT_COLOR
            )
            self.screen.blit(err_surf, (panel_x, 308))
            self.screen.blit(hint_surf, (panel_x, 338))

        self.restart_button.draw(self.screen, mouse_pos)
        self.menu_button.draw(self.screen, mouse_pos)

    def run(self, fps: int = 60) -> None:
        """Run the main Pygame event loop."""
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(fps)
