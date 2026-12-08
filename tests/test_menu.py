import os
from collections.abc import Generator

import pygame
import pytest

from ui.menu import (
    ACTIVE_DIFF_BG_COLOR,
    BUTTON_BG_COLOR,
    VALID_DIFFICULTIES,
    VALID_MODES,
    MainMenu,
)


@pytest.fixture(scope="module", autouse=True)
def pygame_headless() -> Generator[None, None, None]:
    """Initialize and clean up Pygame in headless dummy video mode."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    yield
    pygame.quit()


@pytest.fixture
def menu() -> MainMenu:
    """Return a default MainMenu instance."""
    return MainMenu(width=800, height=600)


# --- Initialization ---


def test_menu_initialization_defaults(menu: MainMenu) -> None:
    """Verify default dimensions, difficulty, and button sets."""
    assert menu.width == 800
    assert menu.height == 600
    assert menu.selected_difficulty == "medium"
    assert set(menu.mode_buttons.keys()) == set(VALID_MODES)
    assert set(menu.difficulty_buttons.keys()) == set(VALID_DIFFICULTIES)
    assert menu.difficulty_buttons["medium"].bg_color == ACTIVE_DIFF_BG_COLOR
    assert menu.difficulty_buttons["easy"].bg_color == BUTTON_BG_COLOR
    assert menu.difficulty_buttons["hard"].bg_color == BUTTON_BG_COLOR


@pytest.mark.parametrize("bad_dim", [0, -100, True, False, "800", None])
def test_menu_rejects_invalid_dimensions(bad_dim: object) -> None:
    """Verify non-positive, boolean, or non-int width/height raise ValueError."""
    with pytest.raises(ValueError, match="width"):
        MainMenu(width=bad_dim)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="height"):
        MainMenu(height=bad_dim)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_diff", ["extreme", "", None, 1, True])
def test_menu_rejects_invalid_default_difficulty(bad_diff: object) -> None:
    """Verify invalid default_difficulty raises ValueError."""
    with pytest.raises(ValueError, match="default_difficulty"):
        MainMenu(default_difficulty=bad_diff)  # type: ignore[arg-type]


# --- Difficulty selection ---


@pytest.mark.parametrize("difficulty", VALID_DIFFICULTIES)
def test_menu_difficulty_selection_updates_active_state(
    menu: MainMenu, difficulty: str
) -> None:
    """Verify clicking a difficulty button updates selected_difficulty and styles."""
    btn = menu.difficulty_buttons[difficulty]
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": btn.rect.center, "button": 1},
    )
    result = menu.handle_event(event)

    assert result is None
    assert menu.selected_difficulty == difficulty
    assert btn.bg_color == ACTIVE_DIFF_BG_COLOR
    for other_diff, other_btn in menu.difficulty_buttons.items():
        if other_diff != difficulty:
            assert other_btn.bg_color == BUTTON_BG_COLOR


# --- Game mode & quit actions ---


@pytest.mark.parametrize("mode", VALID_MODES)
def test_menu_mode_buttons_return_start_game_action(
    menu: MainMenu, mode: str
) -> None:
    """Verify clicking each mode button returns start_game with active difficulty."""
    # Select hard first to verify active difficulty propagates
    hard_btn = menu.difficulty_buttons["hard"]
    menu.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": hard_btn.rect.center, "button": 1})
    )

    mode_btn = menu.mode_buttons[mode]
    result = menu.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": mode_btn.rect.center, "button": 1})
    )

    assert result == {
        "action": "start_game",
        "mode": mode,
        "difficulty": "hard",
    }


def test_menu_quit_button_returns_quit_action(menu: MainMenu) -> None:
    """Verify clicking Quit returns the quit action."""
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": menu.quit_button.rect.center, "button": 1},
    )
    assert menu.handle_event(event) == {"action": "quit"}


# --- Irrelevant events and outside clicks ---


def test_menu_outside_click_returns_none(menu: MainMenu) -> None:
    """Verify clicking outside all buttons returns None without changing state."""
    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": (5, 5), "button": 1})
    assert menu.handle_event(event) is None
    assert menu.selected_difficulty == "medium"


def test_menu_irrelevant_events_return_none(menu: MainMenu) -> None:
    """Verify non-left-click and non-MOUSEBUTTONDOWN events return None."""
    center = menu.mode_buttons["human_vs_ai"].rect.center
    events = [
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": center, "button": 3}),
        pygame.event.Event(pygame.MOUSEBUTTONUP, {"pos": center, "button": 1}),
        pygame.event.Event(pygame.MOUSEMOTION, {"pos": center, "rel": (0, 0), "buttons": (0, 0, 0)}),
        pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN, "mod": 0}),
        pygame.event.Event(pygame.QUIT, {}),
    ]
    for event in events:
        assert menu.handle_event(event) is None
    assert menu.selected_difficulty == "medium"


# --- Drawing ---


def test_menu_draw_renders_on_surface(menu: MainMenu) -> None:
    """Verify draw() renders onto an offscreen Pygame surface without errors."""
    surface = pygame.Surface((800, 600))
    menu.draw(surface, (0, 0))
    # Active difficulty button interior pixel should reflect ACTIVE_DIFF_BG_COLOR
    med_rect = menu.difficulty_buttons["medium"].rect
    assert surface.get_at((med_rect.x + 2, med_rect.y + 2))[:3] == ACTIVE_DIFF_BG_COLOR
