import os
from collections.abc import Generator

import pygame
import pytest

from ui.components import Button


@pytest.fixture(scope="module", autouse=True)
def pygame_headless() -> Generator[None, None, None]:
    """Initialize and clean up Pygame in headless dummy video mode."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    yield
    pygame.quit()


@pytest.fixture
def font() -> pygame.font.Font:
    """Return a default Pygame font for button tests."""
    return pygame.font.Font(None, 24)


@pytest.fixture
def button(font: pygame.font.Font) -> Button:
    """Return a standard Button instance for testing."""
    return Button(
        rect=pygame.Rect(10, 20, 120, 40),
        text="New Game",
        font=font,
        bg_color=(70, 70, 70),
        hover_color=(100, 100, 100),
        text_color=(255, 255, 255),
    )


# --- Initialization ---


def test_button_initialization_stores_attributes_and_copies_rect(
    font: pygame.font.Font,
) -> None:
    """Verify valid arguments are stored and rect is defensively copied."""
    original_rect = pygame.Rect(10, 20, 100, 40)
    btn = Button(
        rect=original_rect,
        text="Play",
        font=font,
        bg_color=(10, 20, 30),
        hover_color=(40, 50, 60),
        text_color=(200, 210, 220),
    )

    assert btn.rect == original_rect
    assert btn.rect is not original_rect
    original_rect.x = 999
    assert btn.rect.x == 10

    assert btn.text == "Play"
    assert btn.font is font
    assert btn.bg_color == (10, 20, 30)
    assert btn.hover_color == (40, 50, 60)
    assert btn.text_color == (200, 210, 220)


@pytest.mark.parametrize("bad_rect", [(10, 20, 100, 40), None, "rect", 123])
def test_button_rejects_invalid_rect_type(
    bad_rect: object, font: pygame.font.Font
) -> None:
    """Verify non-pygame.Rect values raise TypeError."""
    with pytest.raises(TypeError, match="rect"):
        Button(bad_rect, "Play", font)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_text", [123, None, b"Play", ["Play"]])
def test_button_rejects_invalid_text_type(
    bad_text: object, font: pygame.font.Font
) -> None:
    """Verify non-str text values raise TypeError."""
    with pytest.raises(TypeError, match="text"):
        Button(pygame.Rect(0, 0, 50, 20), bad_text, font)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_font", [None, "Arial", 24])
def test_button_rejects_invalid_font_type(bad_font: object) -> None:
    """Verify non-Font values raise TypeError."""
    with pytest.raises(TypeError, match="font"):
        Button(pygame.Rect(0, 0, 50, 20), "Play", bad_font)  # type: ignore[arg-type]


# --- Drawing ---


def test_button_draw_normal_and_hover_colors(button: Button) -> None:
    """Verify normal and hover background colors without mutating stored colors."""
    surface = pygame.Surface((200, 100))

    # Mouse outside -> bg_color
    button.draw(surface, (0, 0))
    assert surface.get_at((button.rect.x + 1, button.rect.y + 1))[:3] == (70, 70, 70)
    assert button.bg_color == (70, 70, 70)
    assert button.hover_color == (100, 100, 100)

    # Mouse inside -> hover_color
    button.draw(surface, (button.rect.x + 2, button.rect.y + 2))
    assert surface.get_at((button.rect.x + 1, button.rect.y + 1))[:3] == (100, 100, 100)
    assert button.bg_color == (70, 70, 70)
    assert button.hover_color == (100, 100, 100)


def test_button_draw_empty_text_does_not_raise(font: pygame.font.Font) -> None:
    """Verify drawing a button with empty text succeeds."""
    surface = pygame.Surface((200, 100))
    btn = Button(pygame.Rect(10, 10, 80, 30), "", font)
    btn.draw(surface, (0, 0))
    assert surface.get_at((11, 11))[:3] == btn.bg_color


# --- Click detection ---


def test_button_is_clicked_left_click_inside(button: Button) -> None:
    """Verify left mouse button down inside rect returns True."""
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (button.rect.centerx, button.rect.centery), "button": 1},
    )
    assert button.is_clicked(event) is True


@pytest.mark.parametrize(
    ("pos", "expected"),
    [
        ((10, 20), True),    # left/top inclusive
        ((129, 59), True),   # just inside right/bottom
        ((130, 20), False),  # right edge exclusive
        ((10, 60), False),   # bottom edge exclusive
        ((9, 20), False),    # just outside left
        ((10, 19), False),   # just outside top
        ((0, 0), False),     # far outside
    ],
)
def test_button_is_clicked_boundary_positions(
    button: Button, pos: tuple[int, int], expected: bool
) -> None:
    """Verify pygame.Rect inclusive top/left and exclusive bottom/right boundaries."""
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": pos, "button": 1},
    )
    assert button.is_clicked(event) is expected


@pytest.mark.parametrize("mouse_button", [2, 3, 4, 5])
def test_button_is_clicked_rejects_non_left_buttons(
    button: Button, mouse_button: int
) -> None:
    """Verify middle, right, and scroll mouse buttons return False."""
    event = pygame.event.Event(
        pygame.MOUSEBUTTONDOWN,
        {"pos": (button.rect.centerx, button.rect.centery), "button": mouse_button},
    )
    assert button.is_clicked(event) is False


def test_button_is_clicked_rejects_other_event_types(button: Button) -> None:
    """Verify MOUSEBUTTONUP, MOUSEMOTION, KEYDOWN, and QUIT return False."""
    center = (button.rect.centerx, button.rect.centery)
    events = [
        pygame.event.Event(pygame.MOUSEBUTTONUP, {"pos": center, "button": 1}),
        pygame.event.Event(pygame.MOUSEMOTION, {"pos": center, "rel": (0, 0), "buttons": (0, 0, 0)}),
        pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN, "mod": 0}),
        pygame.event.Event(pygame.QUIT, {}),
    ]
    for event in events:
        assert button.is_clicked(event) is False
