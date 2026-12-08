import pygame

from ui.components import Button

VALID_MODES: tuple[str, ...] = ("human_vs_ai", "human_vs_human", "ai_vs_ai")
VALID_DIFFICULTIES: tuple[str, ...] = ("easy", "medium", "hard")

MENU_BG_COLOR: tuple[int, int, int] = (24, 48, 32)
TITLE_COLOR: tuple[int, int, int] = (245, 245, 245)
SUBTITLE_COLOR: tuple[int, int, int] = (200, 220, 200)
BUTTON_BG_COLOR: tuple[int, int, int] = (60, 90, 70)
BUTTON_HOVER_COLOR: tuple[int, int, int] = (85, 125, 95)
ACTIVE_DIFF_BG_COLOR: tuple[int, int, int] = (40, 140, 80)
ACTIVE_DIFF_HOVER_COLOR: tuple[int, int, int] = (55, 165, 95)
QUIT_BG_COLOR: tuple[int, int, int] = (130, 55, 55)
QUIT_HOVER_COLOR: tuple[int, int, int] = (165, 75, 75)


class MainMenu:
    """UI-only main menu for selecting Othello game mode and AI difficulty."""

    def __init__(
        self,
        width: int = 800,
        height: int = 600,
        default_difficulty: str = "medium",
    ) -> None:
        if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
            raise ValueError("width must be a positive integer.")
        if isinstance(height, bool) or not isinstance(height, int) or height <= 0:
            raise ValueError("height must be a positive integer.")
        if not isinstance(default_difficulty, str) or default_difficulty not in VALID_DIFFICULTIES:
            raise ValueError("default_difficulty must be 'easy', 'medium', or 'hard'.")

        self.width: int = width
        self.height: int = height
        self.selected_difficulty: str = default_difficulty

        self.title_font: pygame.font.Font = pygame.font.Font(None, 64)
        self.subtitle_font: pygame.font.Font = pygame.font.Font(None, 32)
        self.button_font: pygame.font.Font = pygame.font.Font(None, 30)

        center_x = width // 2
        mode_w, mode_h = 260, 48
        mode_x = center_x - mode_w // 2

        self.mode_buttons: dict[str, Button] = {
            "human_vs_ai": Button(
                pygame.Rect(mode_x, 160, mode_w, mode_h),
                "Human vs AI",
                self.button_font,
                bg_color=BUTTON_BG_COLOR,
                hover_color=BUTTON_HOVER_COLOR,
            ),
            "human_vs_human": Button(
                pygame.Rect(mode_x, 222, mode_w, mode_h),
                "Human vs Human",
                self.button_font,
                bg_color=BUTTON_BG_COLOR,
                hover_color=BUTTON_HOVER_COLOR,
            ),
            "ai_vs_ai": Button(
                pygame.Rect(mode_x, 284, mode_w, mode_h),
                "AI vs AI",
                self.button_font,
                bg_color=BUTTON_BG_COLOR,
                hover_color=BUTTON_HOVER_COLOR,
            ),
        }

        diff_w, diff_h, diff_gap = 100, 42, 16
        total_diff_w = 3 * diff_w + 2 * diff_gap
        diff_start_x = center_x - total_diff_w // 2
        diff_y = 385

        self.difficulty_buttons: dict[str, Button] = {}
        for idx, diff in enumerate(VALID_DIFFICULTIES):
            x = diff_start_x + idx * (diff_w + diff_gap)
            self.difficulty_buttons[diff] = Button(
                pygame.Rect(x, diff_y, diff_w, diff_h),
                diff.capitalize(),
                self.button_font,
                bg_color=BUTTON_BG_COLOR,
                hover_color=BUTTON_HOVER_COLOR,
            )

        self.quit_button: Button = Button(
            pygame.Rect(center_x - 90, 470, 180, 44),
            "Quit",
            self.button_font,
            bg_color=QUIT_BG_COLOR,
            hover_color=QUIT_HOVER_COLOR,
        )

        self._sync_difficulty_button_styles()

    def _sync_difficulty_button_styles(self) -> None:
        """Update difficulty button colors to highlight the active selection."""
        for diff, btn in self.difficulty_buttons.items():
            if diff == self.selected_difficulty:
                btn.bg_color = ACTIVE_DIFF_BG_COLOR
                btn.hover_color = ACTIVE_DIFF_HOVER_COLOR
            else:
                btn.bg_color = BUTTON_BG_COLOR
                btn.hover_color = BUTTON_HOVER_COLOR

    def draw(self, surface: pygame.Surface, mouse_pos: tuple[int, int]) -> None:
        """Draw the menu background, title, difficulty label, and all buttons."""
        surface.fill(MENU_BG_COLOR)

        title_surf = self.title_font.render("Othello AI", True, TITLE_COLOR)
        title_rect = title_surf.get_rect(center=(self.width // 2, 85))
        surface.blit(title_surf, title_rect)

        diff_label = self.subtitle_font.render(
            f"AI Difficulty: {self.selected_difficulty.capitalize()}",
            True,
            SUBTITLE_COLOR,
        )
        diff_rect = diff_label.get_rect(center=(self.width // 2, 355))
        surface.blit(diff_label, diff_rect)

        for btn in self.mode_buttons.values():
            btn.draw(surface, mouse_pos)
        for btn in self.difficulty_buttons.values():
            btn.draw(surface, mouse_pos)
        self.quit_button.draw(surface, mouse_pos)

    def handle_event(self, event: pygame.event.Event) -> dict[str, str] | None:
        """Process a Pygame event and return an action dict or None."""
        for diff, btn in self.difficulty_buttons.items():
            if btn.is_clicked(event):
                self.selected_difficulty = diff
                self._sync_difficulty_button_styles()
                return None

        for mode, btn in self.mode_buttons.items():
            if btn.is_clicked(event):
                return {
                    "action": "start_game",
                    "mode": mode,
                    "difficulty": self.selected_difficulty,
                }

        if self.quit_button.is_clicked(event):
            return {"action": "quit"}

        return None
