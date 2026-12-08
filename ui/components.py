import pygame


class Button:
    """Reusable clickable and hoverable UI button for Pygame."""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        font: pygame.font.Font,
        bg_color: tuple[int, int, int] = (70, 70, 70),
        hover_color: tuple[int, int, int] = (100, 100, 100),
        text_color: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        if not isinstance(rect, pygame.Rect):
            raise TypeError("rect must be a pygame.Rect.")
        if not isinstance(text, str):
            raise TypeError("text must be a str.")
        if not isinstance(font, pygame.font.Font):
            raise TypeError("font must be a pygame.font.Font.")

        self.rect: pygame.Rect = rect.copy()
        self.text: str = text
        self.font: pygame.font.Font = font
        self.bg_color: tuple[int, int, int] = bg_color
        self.hover_color: tuple[int, int, int] = hover_color
        self.text_color: tuple[int, int, int] = text_color

    def draw(
        self,
        surface: pygame.Surface,
        mouse_pos: tuple[int, int],
    ) -> None:
        """Draw the button onto surface, highlighting on hover."""
        color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.bg_color
        pygame.draw.rect(surface, color, self.rect)
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def is_clicked(self, event: pygame.event.Event) -> bool:
        """Return True if event is a left mouse button press inside the button."""
        if event.type != pygame.MOUSEBUTTONDOWN:
            return False
        return event.button == 1 and self.rect.collidepoint(event.pos)
