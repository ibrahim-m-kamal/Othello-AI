from utils.constants import BLACK, BOARD_SIZE, WHITE


def _is_valid_int_pair(value: object) -> bool:
    """Return True if value is a 2-element tuple of non-boolean ints."""
    return (
        isinstance(value, tuple)
        and len(value) == 2
        and all(isinstance(item, int) and not isinstance(item, bool) for item in value)
    )


def pixel_to_board(
    pos: tuple[int, int],
    board_origin: tuple[int, int],
    cell_size: int,
) -> tuple[int, int] | None:
    """Convert screen (x, y) pixel coordinates to (row, col), or None if outside."""
    if isinstance(cell_size, bool) or not isinstance(cell_size, int) or cell_size <= 0:
        return None
    if not _is_valid_int_pair(pos) or not _is_valid_int_pair(board_origin):
        return None

    x, y = pos
    ox, oy = board_origin
    dx = x - ox
    dy = y - oy
    board_px = BOARD_SIZE * cell_size

    if dx < 0 or dy < 0 or dx >= board_px or dy >= board_px:
        return None

    col = dx // cell_size
    row = dy // cell_size
    return (row, col)


def board_to_pixel(
    cell: tuple[int, int],
    board_origin: tuple[int, int],
    cell_size: int,
) -> tuple[int, int]:
    """Convert board (row, col) coordinates to the cell's top-left (x, y) pixel position."""
    if isinstance(cell_size, bool) or not isinstance(cell_size, int) or cell_size <= 0:
        raise ValueError("cell_size must be a positive integer.")
    if not _is_valid_int_pair(board_origin):
        raise ValueError("board_origin must be a 2-tuple of integers.")
    if not _is_valid_int_pair(cell):
        raise ValueError("cell coordinates must be integers within BOARD_SIZE.")

    row, col = cell
    if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
        raise ValueError("cell coordinates must be integers within BOARD_SIZE.")

    ox, oy = board_origin
    return (ox + col * cell_size, oy + row * cell_size)


def format_player_name(player: int | None) -> str:
    """Return 'Black', 'White', or 'Draw' for a valid player constant or None."""
    if player is None:
        return "Draw"
    if isinstance(player, bool) or not isinstance(player, int) or player not in (BLACK, WHITE):
        raise ValueError("player must be BLACK, WHITE, or None.")
    return "Black" if player == BLACK else "White"
