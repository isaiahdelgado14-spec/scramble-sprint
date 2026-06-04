# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the Game

```bash
python game.py
```

No dependencies beyond the Python 3 standard library. No build step, no package manager.

## Architecture

`game.py` is the entire application — a single-file, terminal-based word-unscrambling game for Windows.

### Data flow

1. `main()` loads persistent stats from `scores.json` via `load_scores()`, shows the menu, and loops until the user quits.
2. Difficulty selection (1–4) maps to entries in the `DIFFICULTY` dict, which configures time limit, word pool slice, and points per word.
3. `play_round(difficulty)` runs the core game loop: non-blocking keyboard polling via `msvcrt.kbhit()` / `msvcrt.getwch()`, real-time timer bar rendering, and word-by-word scoring.
4. After each round, `show_leaderboard()` updates and persists high score, total games, and daily streak back to `scores.json`.

### Key structures

- **`DIFFICULTY` dict** — single source of truth for all per-difficulty tuning (time, points, word index range).
- **`WORDS` list** — 38 hardcoded words ordered by length; difficulty tiers slice into this list by index.
- **`scores.json`** — persisted state: `high_score`, `streak`, `last_date`, `total_games`. Created automatically on first run.
- **ANSI constants** — module-level color code strings reused throughout rendering.

### Input handling constraint

Keyboard input uses `msvcrt` (Windows-only). The game **will not run on Linux/macOS** without replacing `getch_nonblocking()` with a platform-appropriate alternative (e.g., `tty`/`termios`). The terminal clear also branches on `os.name == "nt"`.

### Rendering loop

`play_round` polls at ~8 fps (0.12 s sleep per frame). Feedback messages (correct/wrong) are displayed for a fixed duration tracked by a `feedback_until` timestamp rather than a sleep, so the timer continues ticking during feedback.
