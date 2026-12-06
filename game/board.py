from utils.constants import BLACK, BOARD_SIZE, EMPTY, WHITE


def initialize_board() -> list[list[int]]:
    """Create and return a standard 8x8 Othello starting board."""

    board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE

    return board


def copy_board(board: list[list[int]]) -> list[list[int]]:
    """Return an independent copy of the given 8x8 board."""
    return [row[:] for row in board]


def get_flipped_discs(
    board: list[list[int]], move: tuple[int, int], player: int
) -> list[tuple[int, int]]:
    """Return coordinates of opponent discs captured if player plays at move."""
    if player not in (BLACK, WHITE):
        return []

    row, col = move
    if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE) or board[row][col] != EMPTY:
        return []

    opponent = -player
    directions = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1),
    ]
    flipped_discs: list[tuple[int, int]] = []

    for dr, dc in directions:
        r, c = row + dr, col + dc
        captured_in_dir: list[tuple[int, int]] = []

        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == opponent:
            captured_in_dir.append((r, c))
            r += dr
            c += dc

        if (
            captured_in_dir
            and 0 <= r < BOARD_SIZE
            and 0 <= c < BOARD_SIZE
            and board[r][c] == player
        ):
            flipped_discs.extend(captured_in_dir)

    return flipped_discs