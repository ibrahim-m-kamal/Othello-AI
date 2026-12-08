import pygame

from ui.window import GameWindow


def main() -> None:
    """Initialize Pygame, run the Othello GameWindow, and quit cleanly."""
    pygame.init()
    try:
        window = GameWindow()
        window.run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
