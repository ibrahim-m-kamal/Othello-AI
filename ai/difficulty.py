DIFFICULTY_DEPTHS: dict[str, int] = {
    "easy": 1,
    "medium": 3,
    "hard": 5,
}


def get_search_depth(difficulty: str) -> int:
    """Return the search depth for a valid AI difficulty level."""
    if not isinstance(difficulty, str) or difficulty not in DIFFICULTY_DEPTHS:
        raise ValueError(
            "difficulty must be one of: 'easy', 'medium', or 'hard'."
        )
    return DIFFICULTY_DEPTHS[difficulty]
