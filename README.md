# Scramble Sprint

A fast-paced terminal word-unscrambling game for Windows.

## How to play

```
python game.py
```

Pick a difficulty, then type the unscrambled word before the timer runs out. Hit **Enter** to submit, **Tab** to skip (3 skips per round), **Esc** to quit early.

## Difficulty levels

| Level  | Word length | Time | Points each |
|--------|-------------|------|-------------|
| Easy   | 3 letters   | 45s  | 1           |
| Medium | 4–5 letters | 60s  | 2           |
| Hard   | 6–7 letters | 75s  | 3           |
| Expert | 8+ letters  | 90s  | 5           |

## Requirements

- Python 3.x
- Windows (uses `msvcrt` for keyboard input)

High scores and daily streaks are saved to `scores.json` in the same folder.
