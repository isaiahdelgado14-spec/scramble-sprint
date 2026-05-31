import random
import time
import json
import os
import sys
import msvcrt

SCORES_FILE = os.path.join(os.path.dirname(__file__), "scores.json")

WORDS = [
    # easy
    "cat", "dog", "sun", "map", "cup", "hat", "run", "fly", "sky", "ice",
    "fox", "box", "key", "gem", "web", "net", "log", "top", "arm", "ear",
    # medium
    "plant", "cloud", "storm", "blaze", "quick", "sword", "flame", "brave",
    "crisp", "gloom", "fresh", "perch", "dwarf", "pixel", "twirl", "scout",
    # hard
    "sphinx", "frenzy", "blazing", "quantum", "vortex", "crystal", "phantom",
    "eclipse", "glacier", "typhoon", "chimney", "lantern", "triumph", "journey",
    # expert
    "labyrinth", "phosphor", "spectrum", "symphony", "champion", "algorithm",
    "adventure", "telescope", "blueprint", "curiosity", "discovery", "invisible",
]

DIFFICULTY = {
    "easy":   {"time": 45, "words": [w for w in WORDS if len(w) <= 3],  "points": 1},
    "medium": {"time": 60, "words": [w for w in WORDS if 4 <= len(w) <= 5], "points": 2},
    "hard":   {"time": 75, "words": [w for w in WORDS if 6 <= len(w) <= 7], "points": 3},
    "expert": {"time": 90, "words": [w for w in WORDS if len(w) >= 8],  "points": 5},
}

# ANSI colours
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
MAGENTA= "\033[95m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

ASCII_TITLE = f"""{CYAN}{BOLD}
  ███████╗ ██████╗██████╗  █████╗ ███╗   ███╗██████╗ ██╗     ███████╗
  ██╔════╝██╔════╝██╔══██╗██╔══██╗████╗ ████║██╔══██╗██║     ██╔════╝
  ███████╗██║     ██████╔╝███████║██╔████╔██║██████╔╝██║     █████╗
  ╚════██║██║     ██╔══██╗██╔══██║██║╚██╔╝██║██╔══██╗██║     ██╔══╝
  ███████║╚██████╗██║  ██║██║  ██║██║ ╚═╝ ██║██████╔╝███████╗███████╗
  ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═════╝ ╚══════╝╚══════╝
{YELLOW}  ███████╗██████╗ ██████╗ ██╗███╗   ██╗████████╗
  ██╔════╝██╔══██╗██╔══██╗██║████╗  ██║╚══██╔══╝
  ███████╗██████╔╝██████╔╝██║██╔██╗ ██║   ██║
  ╚════██║██╔═══╝ ██╔══██╗██║██║╚██╗██║   ██║
  ███████║██║     ██║  ██║██║██║ ╚████║   ██║
  ╚══════╝╚═╝     ╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝   ╚═╝  {RESET}"""

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def load_scores():
    if os.path.exists(SCORES_FILE):
        with open(SCORES_FILE) as f:
            return json.load(f)
    return {"high_score": 0, "streak": 0, "last_date": "", "total_games": 0}

def save_scores(data):
    with open(SCORES_FILE, "w") as f:
        json.dump(data, f, indent=2)

def scramble(word):
    letters = list(word)
    while True:
        random.shuffle(letters)
        s = "".join(letters)
        if s != word:
            return s

def color_timer(seconds, total):
    ratio = seconds / total
    if ratio > 0.5:
        color = GREEN
    elif ratio > 0.25:
        color = YELLOW
    else:
        color = RED
    bar_len = 30
    filled = int(bar_len * ratio)
    bar = "█" * filled + "░" * (bar_len - filled)
    return f"{color}[{bar}] {seconds:2d}s{RESET}"

def getch_nonblocking():
    """Return accumulated typed chars without blocking."""
    chars = []
    while msvcrt.kbhit():
        ch = msvcrt.getwche()
        if ch in ("\r", "\n"):
            return "".join(chars), True   # submitted
        if ch == "\x08":                  # backspace
            if chars:
                chars.pop()
                sys.stdout.write("\b \b")
                sys.stdout.flush()
        else:
            chars.append(ch)
    return "".join(chars), False

def play_round(difficulty_key):
    cfg = DIFFICULTY[difficulty_key]
    word_pool = cfg["words"][:]
    random.shuffle(word_pool)
    total_time = cfg["time"]
    pts_each = cfg["points"]

    score = 0
    word_idx = 0
    deadline = time.time() + total_time
    current_word = word_pool[word_idx % len(word_pool)]
    scrambled = scramble(current_word)
    typed = []
    skips = 3
    feedback = ""
    feedback_until = 0

    while True:
        remaining = max(0, int(deadline - time.time()))

        clear()
        print(ASCII_TITLE)
        print(f"\n  Difficulty: {BOLD}{difficulty_key.upper()}{RESET}   "
              f"Score: {CYAN}{BOLD}{score}{RESET}   "
              f"Skips left: {YELLOW}{skips}{RESET}\n")
        print(f"  {color_timer(remaining, total_time)}\n")

        if time.time() < feedback_until:
            print(f"  {feedback}\n")
        else:
            print()

        print(f"  Scrambled:  {MAGENTA}{BOLD}{scrambled.upper()}{RESET}")
        print(f"  Your guess: {BOLD}{''.join(typed)}{RESET}_\n")
        print(f"  {DIM}[Enter] submit   [Tab] skip ({skips} left)   [Esc] quit{RESET}")

        if remaining == 0:
            break

        time.sleep(0.12)

        # poll keyboard
        new_chars = []
        submit = False
        skip = False
        quit_game = False

        while msvcrt.kbhit():
            raw = msvcrt.getwch()
            if raw == "\r":
                submit = True
                break
            elif raw == "\x1b":
                quit_game = True
                break
            elif raw == "\t":
                skip = True
                break
            elif raw == "\x08":
                if typed:
                    typed.pop()
                    sys.stdout.write("\b \b")
            else:
                if raw.isprintable():
                    typed.append(raw)

        if quit_game:
            return score, True  # True = user quit early

        if submit:
            guess = "".join(typed).strip().lower()
            typed.clear()
            if guess == current_word:
                score += pts_each
                feedback = f"{GREEN}CORRECT! +{pts_each} pts  ({current_word}){RESET}"
            else:
                feedback = f"{RED}Wrong — the word was: {BOLD}{current_word}{RESET}"
            feedback_until = time.time() + 1.5
            word_idx += 1
            current_word = word_pool[word_idx % len(word_pool)]
            scrambled = scramble(current_word)

        if skip and skips > 0:
            skips -= 1
            typed.clear()
            feedback = f"{YELLOW}Skipped — the word was: {current_word}{RESET}"
            feedback_until = time.time() + 1.0
            word_idx += 1
            current_word = word_pool[word_idx % len(word_pool)]
            scrambled = scramble(current_word)

    return score, False

def show_leaderboard(scores, new_score):
    today = time.strftime("%Y-%m-%d")
    is_new_best = new_score > scores["high_score"]
    if is_new_best:
        scores["high_score"] = new_score
    if scores["last_date"] == today:
        scores["streak"] = scores.get("streak", 0) + 1
    else:
        scores["streak"] = 1
    scores["last_date"] = today
    scores["total_games"] = scores.get("total_games", 0) + 1
    save_scores(scores)

    clear()
    print(ASCII_TITLE)
    print(f"\n  {'='*54}")
    print(f"  {'GAME OVER':^54}")
    print(f"  {'='*54}\n")
    print(f"  This round:   {CYAN}{BOLD}{new_score} pts{RESET}")
    print(f"  High score:   {YELLOW}{BOLD}{scores['high_score']} pts{RESET}"
          + (f"  {GREEN}← NEW BEST!{RESET}" if is_new_best else ""))
    print(f"  Daily streak: {MAGENTA}{BOLD}{scores['streak']} day(s){RESET}")
    print(f"  Total games:  {scores['total_games']}\n")

def main():
    os.system("color")  # enable ANSI on Windows cmd
    scores = load_scores()

    while True:
        clear()
        print(ASCII_TITLE)
        print(f"\n  High score: {YELLOW}{BOLD}{scores['high_score']} pts{RESET}   "
              f"Streak: {MAGENTA}{BOLD}{scores['streak']} day(s){RESET}\n")
        print(f"  Choose difficulty:\n")
        print(f"  {BOLD}1{RESET} — Easy   (3-letter words, 45s, 1pt each)")
        print(f"  {BOLD}2{RESET} — Medium (4-5 letters, 60s, 2pts each)")
        print(f"  {BOLD}3{RESET} — Hard   (6-7 letters, 75s, 3pts each)")
        print(f"  {BOLD}4{RESET} — Expert (8+ letters, 90s, 5pts each)")
        print(f"  {BOLD}Q{RESET} — Quit\n")
        print(f"  {DIM}Press a key to start...{RESET}")

        key = msvcrt.getwch().lower()
        diff_map = {"1": "easy", "2": "medium", "3": "hard", "4": "expert"}
        if key == "q":
            clear()
            print("\n  Thanks for playing Scramble Sprint! Goodbye.\n")
            break
        if key not in diff_map:
            continue

        score, quit_early = play_round(diff_map[key])
        if not quit_early or score > 0:
            show_leaderboard(scores, score)
            print(f"\n  Press any key to return to menu...")
            msvcrt.getwch()

if __name__ == "__main__":
    main()
