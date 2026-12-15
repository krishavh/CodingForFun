# Daily Terminal Drop
# Date: 2026-12-15
# Title: Vesper Glass: Glaze each leaded window from the counts on its edges

#!/usr/bin/env python3
"""Vesper Glass: glaze each leaded window from the counts on its edges."""
# Daily Terminal Drop

import sys

CLEAR = "\033[2J\033[H"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
AMBER = "\033[38;5;214m"
GLAZE = "\033[38;5;180m"
LEAD = "\033[38;5;244m"
SEA = "\033[38;5;68m"
GOLD = "\033[38;5;221m"

WINDOWS = [
    ("The Heart", [
        ".#.#.",
        "#####",
        "#####",
        ".###.",
        "..#..",
    ]),
    ("The Teacup", [
        "......",
        "######",
        "#....#",
        "#....#",
        ".####.",
        "..##..",
    ]),
    ("The Key", [
        "..###..",
        "..#.#..",
        "..#.#..",
        "..###..",
        "..#....",
        "..#....",
        "..###..",
    ]),
]

HINTS_PER_WINDOW = 2


def runs(line):
    """Lengths of the runs of '#' in one row or column."""
    out, n = [], 0
    for ch in line + ".":
        if ch == "#":
            n += 1
        elif n:
            out.append(n)
            n = 0
    return out or [0]


def clues(lines):
    return [runs(line) for line in lines]


def row_lines(pattern):
    return ["".join("#" if ch == "#" else "." for ch in row) for row in pattern]


def col_lines(pattern):
    n = len(pattern)
    return ["".join(pattern[r][c] for r in range(n)) for c in range(n)]


def solved(grid, rc, cc):
    n = len(grid)
    rows = ["".join("#" if v == "#" else "." for v in grid[r]) for r in range(n)]
    cols = ["".join("#" if grid[r][c] == "#" else "." for r in range(n))
            for c in range(n)]
    return clues(rows) == rc and clues(cols) == cc


def render(grid, rc, cc, reveal=False):
    n = len(grid)
    cw = 2
    left = max(len(" ".join(map(str, c))) for c in rc) + 2
    top = max(len(c) for c in cc)
    out = []
    for i in range(top):
        line = " " * left
        for c in range(n):
            k = len(cc[c]) - top + i
            text = str(cc[c][k]) if 0 <= k else ""
            line += text.rjust(cw)
        out.append(LEAD + line + RESET)
    out.append(LEAD + " " * left + "┌" + "─" * (cw * n) + "┐" + RESET)
    for r in range(n):
        clue = " ".join(map(str, rc[r])).rjust(left - 1) + " "
        cells = []
        for c in range(n):
            v = grid[r][c]
            if v == "#":
                cells.append(AMBER + "██" + RESET)
            elif v == "x" and not reveal:
                cells.append(SEA + " ×" + RESET)
            else:
                cells.append(DIM + " ·" + RESET)
        out.append(BOLD + clue + RESET + LEAD + "│" + RESET +
                   "".join(cells) + LEAD + "│" + RESET)
    out.append(LEAD + " " * left + "└" + "─" * (cw * n) + "┘" + RESET)
    return "\n".join(out)


def ask(prompt):
    print(prompt, end="", flush=True)
    line = sys.stdin.readline()
    if line == "":
        return None
    return line.strip().lower()


def play_window(number, total, name, pattern, score):
    n = len(pattern)
    rc = clues(row_lines(pattern))
    cc = clues(col_lines(pattern))
    grid = [["." for _ in range(n)] for _ in range(n)]
    hints_left = HINTS_PER_WINDOW
    print()
    print(BOLD + f"Window {number} of {total}" + RESET +
          DIM + f" — a {n} by {n} pane waits for its picture." + RESET)
    print(DIM + "Numbers on the edges count the runs of amber glass in" +
          " that row or column." + RESET)
    print()
    while True:
        print(render(grid, rc, cc))
        if solved(grid, rc, cc):
            break
        raw = ask(BOLD + "glass> " + RESET)
        if raw is None or raw in ("q", "quit", "exit"):
            return False
        if raw in ("h", "help", "?"):
            print(DIM + "Type a row and a column, like 2 4, to change a pane:")
            print("  ·  still clear   ██  glazed   ×  ruled out" + RESET)
            continue
        if raw == "hint":
            if hints_left <= 0:
                print(DIM + "No hints left for this window." + RESET)
                continue
            for r in range(n):
                for c in range(n):
                    if pattern[r][c] == "#" and grid[r][c] != "#":
                        grid[r][c] = "#"
                        hints_left -= 1
                        score["moves"] += 1
                        print(GLAZE + f"A trace of amber shows at row {r + 1}," +
                              f" column {c + 1}." + RESET)
                        break
                else:
                    continue
                break
            continue
        parts = raw.replace(",", " ").split()
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            print(DIM + "Give me a row and a column, like 3 2. " +
                  "Type help for the rules." + RESET)
            continue
        r, c = int(parts[0]) - 1, int(parts[1]) - 1
        if not (0 <= r < n and 0 <= c < n):
            print(DIM + f"That pane is outside the frame (1 to {n})." + RESET)
            continue
        v = grid[r][c]
        grid[r][c] = "." if v == "x" else ("x" if v == "#" else "#")
        score["moves"] += 1
    print(GLAZE + BOLD + f"  The window lights: {name}." + RESET)
    print(render(grid, rc, cc, reveal=True))
    print(DIM + f"  Glazed in {score['moves']} touches." + RESET)
    return True


def main():
    score = {"moves": 0}
    if sys.stdout.isatty():
        print(CLEAR, end="")
    print(BOLD + GLAZE + "Vesper Glass" + RESET)
    print(DIM + "Three leaded windows lie dark in the workshop. Row and" +
          " column clues\ncount the amber panes. Type 'r c' to touch a" +
          " pane, 'hint' for help,\n'help' for the rules, 'q' to leave."
          + RESET)
    for i, (name, pattern) in enumerate(WINDOWS, 1):
        if len(set(len(row) for row in pattern)) != 1 or \
                len(pattern[0]) != len(pattern):
            print("A pane pattern is not square.")
            return
        if not play_window(i, len(WINDOWS), name, pattern, score):
            print(DIM + "You set the lantern down. The glass stays dark." +
                  RESET)
            return
    print()
    print(BOLD + GOLD + "Every window burns amber now, and the vesper" +
          " hour glows inside." + RESET)
    print(DIM + f"The whole workshop took {score['moves']} touches." + RESET)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nThe lantern goes dark.")
        sys.exit(0)
