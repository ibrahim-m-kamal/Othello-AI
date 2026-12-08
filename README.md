# Othello-AI

An AI-powered **Othello (Reversi)** desktop game built with Python and Pygame, featuring Minimax with Alpha-Beta pruning, a phase-weighted heuristic evaluation function, and background AI execution.

## Features

- **Three Game Modes:** Human vs AI, Human vs Human, and AI vs AI.
- **Three AI Difficulty Levels:** Easy (depth 1), Medium (depth 3), and Hard (depth 5).
- **Visual Indicators:** Legal move highlights and last-move highlight on the 8x8 board.
- **Live Game Info:** Real-time Black, White, and Empty disc counts, turn indicator, and winner/draw display.
- **Forced-Pass Handling:** Automatically passes when a player has no legal moves and ends the game when neither player can move.
- **Background AI Execution:** Runs AI search on a background thread so the Pygame window remains responsive.
- **Session Controls & Error Feedback:** Restart and Main Menu buttons, plus visible UI feedback if an AI worker error occurs.

## Game Modes

- **Human vs AI:** Play as Black against the White AI opponent.
- **Human vs Human:** Local two-player mode on the same machine.
- **AI vs AI:** Watch two AI players compete automatically at the selected difficulty.

## AI Implementation

- **Search Algorithms:** `ai/minimax.py` implements standard Minimax, while `ai/alpha_beta.py` implements Alpha-Beta pruning, which `AIPlayer` uses during gameplay.
- **Difficulty Mapping (`ai/difficulty.py`):**
  - `easy` → search depth `1`
  - `medium` → search depth `3`
  - `hard` → search depth `5`
- **Phase-Weighted Evaluation (`ai/evaluation.py`):** Adjusts weights across Opening (0–20 discs), Middlegame (21–48 discs), and Endgame (49–64 discs) using five factors:
  - Corner Control (with conservative X-square and C-square penalties when the adjacent corner is empty)
  - Mobility
  - Disc Difference
  - Edge Control
  - Stability

## Installation

Requires Python 3.10+ (PEP 604 union type syntax; verified on **Python 3.13.2**).

From the project root directory (`Othello-AI`), run in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## How to Run

```powershell
python main.py
```

## How to Play

All interactions use the **left mouse button**:

1. On the **Main Menu**, select a game mode (`Human vs AI`, `Human vs Human`, or `AI vs AI`) and AI difficulty (`Easy`, `Medium`, or `Hard`), then click **Start**.
2. During a human turn, click any **highlighted legal cell** to place a disc and flip opponent discs.
3. If a player has no legal moves, the turn passes automatically. The game ends when the board is full or neither player has legal moves; the player with more discs wins.
4. Click **Restart** to reset the current match, **Main Menu** to return to the menu, or close the window (`X`) to quit.

## Running Tests

```powershell
python -m pytest -q
```

*(Latest verified baseline: 449 passing tests.)*

## Project Structure

```text
Othello-AI/
├── main.py                # Application entry point
├── requirements.txt       # Pinned runtime and test dependencies
├── ai/
│   ├── alpha_beta.py      # Alpha-Beta pruning search
│   ├── difficulty.py      # Difficulty-to-depth mapping
│   ├── evaluation.py      # Phase-weighted 5-factor heuristic
│   └── minimax.py         # Baseline Minimax search
├── game/
│   ├── board.py           # Board initialization, copying, disc flipping
│   ├── game_state.py      # GameState, turns, passes, scoring, history
│   ├── player.py          # Player, HumanPlayer, AIPlayer, AIDecision
│   └── rules.py           # Legal move generation and move execution
├── ui/
│   ├── board_renderer.py  # 8x8 board, discs, legal/last-move highlights
│   ├── components.py      # Reusable Button component
│   ├── menu.py            # MainMenu screen
│   └── window.py          # GameWindow, event loop, background AI worker
├── utils/
│   ├── constants.py       # BOARD_SIZE, EMPTY, BLACK, WHITE
│   └── helpers.py         # Coordinate conversion and name formatting
└── tests/                 # Unit and integration test suite
```

## Technologies

- **Python** (verified on 3.13.2)
- **Pygame** (`pygame==2.6.1`)
- **pytest** (`pytest==9.2.0`)
