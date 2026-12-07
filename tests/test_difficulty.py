import pytest

from ai.difficulty import get_search_depth


def test_easy_difficulty_returns_depth_1() -> None:
    """Verify 'easy' difficulty maps to search depth 1."""
    assert get_search_depth("easy") == 1


def test_medium_difficulty_returns_depth_3() -> None:
    """Verify 'medium' difficulty maps to search depth 3."""
    assert get_search_depth("medium") == 3


def test_hard_difficulty_returns_depth_5() -> None:
    """Verify 'hard' difficulty maps to search depth 5."""
    assert get_search_depth("hard") == 5


@pytest.mark.parametrize("invalid_difficulty", ["expert", "", "normal"])
def test_invalid_difficulty_string_raises_value_error(invalid_difficulty: str) -> None:
    """Verify unknown or empty difficulty strings raise ValueError."""
    with pytest.raises(ValueError, match="difficulty must be one of"):
        get_search_depth(invalid_difficulty)


@pytest.mark.parametrize("unnormalized", ["Easy", "MEDIUM", "HARD", " easy", "medium "])
def test_difficulty_is_case_sensitive_and_not_normalized(unnormalized: str) -> None:
    """Verify difficulty lookup is strictly lowercase without whitespace stripping."""
    with pytest.raises(ValueError, match="difficulty must be one of"):
        get_search_depth(unnormalized)


@pytest.mark.parametrize("non_string", [None, 1, 3, True, ["easy"]])
def test_non_string_difficulty_raises_value_error(non_string: object) -> None:
    """Verify non-string difficulty inputs raise ValueError."""
    with pytest.raises(ValueError, match="difficulty must be one of"):
        get_search_depth(non_string)  # type: ignore[arg-type]
