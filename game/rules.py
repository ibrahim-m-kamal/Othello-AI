from game.board import copy_board, get_flipped_discs
from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def get_legal_moves(board: list[list[int]], player: int) -> list[tuple[int, int]]:
    """Return a list of all legal (row, col) moves for the given player."""
    if player not in (BLACK, WHITE):
        return []

    legal_moves: list[tuple[int, int]] = []

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] == EMPTY and get_flipped_discs(board, (row, col), player):
                legal_moves.append((row, col))

    return legal_moves


def make_move(
    board: list[list[int]], move: tuple[int, int], player: int
) -> list[list[int]]:
    """Apply a legal move for player on a copy of the board and return the new board."""
    if player not in (BLACK, WHITE):
        raise ValueError(f"Invalid player: {player!r}. Expected BLACK or WHITE.")

    flipped_discs = get_flipped_discs(board, move, player)
    if not flipped_discs:
        raise ValueError(f"Illegal move {move} for player {player}.")

    new_board = copy_board(board)
    row, col = move
    new_board[row][col] = player

    for r, c in flipped_discs:
        new_board[r][c] = player

    return new_board
