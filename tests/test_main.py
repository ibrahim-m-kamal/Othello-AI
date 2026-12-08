import importlib

import pygame
import pytest

import main as main_module
import ui.window as window_module


def test_main_initializes_pygame_before_creating_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify pygame.init() runs before GameWindow construction and run() is called."""
    calls: list[str] = []

    def fake_init() -> tuple[int, int]:
        calls.append("init")
        return (0, 0)

    def fake_quit() -> None:
        calls.append("quit")

    class FakeWindow:
        def __init__(self) -> None:
            calls.append("window_init")

        def run(self) -> None:
            calls.append("run")

    monkeypatch.setattr(pygame, "init", fake_init)
    monkeypatch.setattr(pygame, "quit", fake_quit)
    monkeypatch.setattr(main_module, "GameWindow", FakeWindow)

    main_module.main()

    assert calls == ["init", "window_init", "run", "quit"]


def test_main_quits_pygame_after_normal_exit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify pygame.quit() is called after GameWindow.run() exits normally."""
    quit_called = False

    def fake_quit() -> None:
        nonlocal quit_called
        quit_called = True

    class FakeWindow:
        def run(self) -> None:
            pass

    monkeypatch.setattr(pygame, "init", lambda: (0, 0))
    monkeypatch.setattr(pygame, "quit", fake_quit)
    monkeypatch.setattr(main_module, "GameWindow", FakeWindow)

    main_module.main()

    assert quit_called is True


def test_main_quits_pygame_when_run_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify exception from run() propagates and pygame.quit() still runs."""
    quit_called = False

    def fake_quit() -> None:
        nonlocal quit_called
        quit_called = True

    class FakeWindow:
        def run(self) -> None:
            raise RuntimeError("run failed")

    monkeypatch.setattr(pygame, "init", lambda: (0, 0))
    monkeypatch.setattr(pygame, "quit", fake_quit)
    monkeypatch.setattr(main_module, "GameWindow", FakeWindow)

    with pytest.raises(RuntimeError, match="run failed"):
        main_module.main()

    assert quit_called is True


def test_main_quits_pygame_when_window_construction_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify exception from GameWindow() propagates and pygame.quit() still runs."""
    quit_called = False

    def fake_quit() -> None:
        nonlocal quit_called
        quit_called = True

    class FailingWindow:
        def __init__(self) -> None:
            raise RuntimeError("window init failed")

    monkeypatch.setattr(pygame, "init", lambda: (0, 0))
    monkeypatch.setattr(pygame, "quit", fake_quit)
    monkeypatch.setattr(main_module, "GameWindow", FailingWindow)

    with pytest.raises(RuntimeError, match="window init failed"):
        main_module.main()

    assert quit_called is True


def test_import_main_does_not_initialize_or_launch_game(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify importing main does not call pygame.init(), quit(), or launch GameWindow."""
    init_called = False
    quit_called = False
    window_created = False
    run_called = False

    def fake_init() -> tuple[int, int]:
        nonlocal init_called
        init_called = True
        return (0, 0)

    def fake_quit() -> None:
        nonlocal quit_called
        quit_called = True

    class SpyWindow:
        def __init__(self) -> None:
            nonlocal window_created
            window_created = True

        def run(self) -> None:
            nonlocal run_called
            run_called = True

    try:
        with monkeypatch.context() as mp:
            mp.setattr(pygame, "init", fake_init)
            mp.setattr(pygame, "quit", fake_quit)
            mp.setattr(window_module, "GameWindow", SpyWindow)

            importlib.reload(main_module)

            assert init_called is False
            assert quit_called is False
            assert window_created is False
            assert run_called is False
    finally:
        importlib.reload(main_module)
