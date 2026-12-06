from game.board import initialize_board
from game.rules import get_legal_moves, make_move
from utils.constants import BLACK, EMPTY, WHITE


class GameState:
    """Represent the current state of an Othello game."""

    def __init__(self) -> None:
        """Initialize a new Othello game state with the standard starting board."""
        self.board: list[list[int]] = initialize_board()
        self.current_player: int = BLACK
        self.consecutive_passes: int = 0
        self.move_history: list = []
        self.game_over: bool = False

    def play_move(self, move: tuple[int, int]) -> None:
        """Execute a move for the current player and advance the turn."""
        if self.game_over:
            raise ValueError("Cannot play a move after the game is over.")

        self.board = make_move(self.board, move, self.current_player)
        self.move_history.append({"player": self.current_player, "move": move})
        self.consecutive_passes = 0
        self.current_player = WHITE if self.current_player == BLACK else BLACK
        self.update_game_status()

    def pass_turn(self) -> None:
        """Pass the current player's turn when no legal moves are available."""
        if self.game_over:
            raise ValueError("Cannot pass turn after the game is over.")

        if get_legal_moves(self.board, self.current_player):
            raise ValueError("Cannot pass turn when legal moves are available.")

        self.move_history.append(
            {"player": self.current_player, "move": None, "action": "pass"}
        )
        self.consecutive_passes += 1
        self.current_player = WHITE if self.current_player == BLACK else BLACK
        self.update_game_status()

    def is_game_over(self) -> bool:
        """Return True if the board is full or neither player has a legal move."""
        has_empty = any(EMPTY in row for row in self.board)
        if not has_empty:
            return True

        black_moves = get_legal_moves(self.board, BLACK)
        white_moves = get_legal_moves(self.board, WHITE)
        if not black_moves and not white_moves:
            return True

        return False

    def update_game_status(self) -> bool:
        """Update and return the game_over flag using is_game_over()."""
        self.game_over = self.is_game_over()
        return self.game_over

    def get_score(self) -> dict[str, int]:
        """Return the current counts of BLACK, WHITE, and EMPTY cells on the board."""
        black_count = 0
        white_count = 0
        empty_count = 0

        for row in self.board:
            for cell in row:
                if cell == BLACK:
                    black_count += 1
                elif cell == WHITE:
                    white_count += 1
                elif cell == EMPTY:
                    empty_count += 1

        return {
            "black": black_count,
            "white": white_count,
            "empty": empty_count,
        }

    def get_winner(self) -> int | None:
        """Return BLACK or WHITE for the leading player, or None on a tie."""
        score = self.get_score()
        if score["black"] > score["white"]:
            return BLACK
        if score["white"] > score["black"]:
            return WHITE
        return None

    def reset(self) -> None:
        """Reset the game state to a fresh starting Othello game."""
        self.board = initialize_board()
        self.current_player = BLACK
        self.consecutive_passes = 0
        self.move_history = []
        self.game_over = False
