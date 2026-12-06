import copy
import unittest

from game.game_state import GameState
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def _empty_board() -> list[list[int]]:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


class TestGameStateConsecutivePasses(unittest.TestCase):
    def test_pass_followed_by_legal_move_resets_consecutive_passes(self) -> None:
        state = GameState()
        state.board = _empty_board()
        state.board[0][0] = WHITE
        state.board[0][1] = BLACK
        state.current_player = BLACK

        state.pass_turn()
        self.assertEqual(state.consecutive_passes, 1)
        self.assertEqual(state.current_player, WHITE)

        state.play_move((0, 2))
        self.assertEqual(state.consecutive_passes, 0)
        self.assertEqual(state.current_player, BLACK)

    def test_game_ends_after_pass_when_neither_player_has_legal_moves(self) -> None:
        state = GameState()
        state.board = _empty_board()
        state.board[0][0] = BLACK
        state.current_player = BLACK

        state.pass_turn()

        # Neither player has legal moves, so the game ends immediately.
        self.assertEqual(state.consecutive_passes, 1)
        self.assertTrue(state.game_over)

        # A further pass must be rejected after the game has ended.
        with self.assertRaises(ValueError):
            state.pass_turn()

        self.assertEqual(state.consecutive_passes, 1)
        self.assertTrue(state.game_over)

    def test_invalid_move_does_not_reset_consecutive_passes_or_alter_state(self) -> None:
        state = GameState()
        state.board = _empty_board()
        state.board[0][0] = WHITE
        state.board[0][1] = BLACK
        state.current_player = BLACK

        state.pass_turn()
        self.assertEqual(state.consecutive_passes, 1)

        board_before = copy.deepcopy(state.board)
        history_before = copy.deepcopy(state.move_history)
        player_before = state.current_player

        with self.assertRaises(ValueError):
            state.play_move((0, 0))

        self.assertEqual(state.consecutive_passes, 1)
        self.assertEqual(state.board, board_before)
        self.assertEqual(state.move_history, history_before)
        self.assertEqual(state.current_player, player_before)


if __name__ == "__main__":
    unittest.main()
