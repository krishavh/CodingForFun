# Daily Terminal Drop
# Date: 2026-12-08
# Title: Lantern Festival: Light every lantern before the night runs out

#!/usr/bin/env python3
"""Lantern Festival: Light every lantern on the grid before the night ends.

Tapping a lantern toggles it and its neighbours. Light them all to win.
Each tap costs a moment of the night; run out of night and the festival ends.
"""
import os
import random
import sys
import time

CLEAR = "\033[2J\033[H"
HIDDEN = "\033[?25l"
SHOWN = "\033[?25h"
RESET = "\033[0m"
GOLD = "\033[38;5;220m"
DIM = "\033[38;5;240m"
RED = "\033[38;5;203m"
GREEN = "\033[38;5;114m"


def lit_cell(grid, r, c, size):
    """Toggle (r,c) and its orthogonal neighbours; return new grid."""
    g = [row[:] for row in grid]
    for dr, dc in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < size and 0 <= nc < size:
            g[nr][nc] = not g[nr][nc]
    return g


def scramble(size, rng, taps):
    """Start from all-lit and apply random taps so a solution exists."""
    g = [[True] * size for _ in range(size)]
    for _ in range(taps):
        g = lit_cell(g, rng.randrange(size), rng.randrange(size), size)
    if all(g[r][c] for r in range(size) for c in range(size)):
        g = lit_cell(g, rng.randrange(size), rng.randrange(size), size)
    return g


def draw(grid, size, night_left, moves, cur=None):
    os.system("clear" if os.name == "nt" else "printf '\033[2J\033[H'")
    print(f"{GOLD}  ~ LANTERN FESTIVAL ~{RESET}  light them all before night ends")
    print()
    for r in range(size):
        line = "   "
        for c in range(size):
            at = cur == (r, c)
            if grid[r][c]:
                cell = f"{GREEN}(*){RESET}"
            else:
                cell = f"{DIM}( ){RESET}"
            line += f" {'[' + cell + '] ' if at else ' ' + cell + '  '}"
        print(line)
    print()
    bar = "#" * night_left + "." * (12 - night_left)
    color = GOLD if night_left > 4 else RED
    print(f"   night: {color}{bar}{RESET}  ({night_left} taps left)")
    print(f"   moves: {moves}    arrows/WASD to aim, ENTER to tap, q to quit")


def main():
    print(HIDDEN, end="")
    try:
        rng = random.Random()
        size = 5
        grid = scramble(size, rng, rng.randint(6, 10))
        night = 12
        moves = 0
        r, c = size // 2, size // 2
        while True:
            draw(grid, size, night, moves, cur=(r, c))
            if all(grid[i][j] for i in range(size) for j in range(size)):
                print(f"\n{GOLD}  Every lantern glows. The festival is saved!{RESET}")
                print(f"  You used {moves} taps with {night} moments to spare.")
                break
            if night <= 0:
                print(f"\n{RED}  The night ran out. The lanterns stay dark...{RESET}")
                break
            key = ""
            try:
                import tty
                import termios
                import select
                fd = sys.stdin.fileno()
                old = termios.tcgetattr(fd)
                try:
                    tty.setraw(fd)
                    key = sys.stdin.read(1)
                    if key == "\x1b":  # arrow keys: ESC [ X
                        if select.select([sys.stdin], [], [], 0.05)[0]:
                            k2 = sys.stdin.read(1)
                            if select.select([sys.stdin], [], [], 0.05)[0]:
                                k3 = sys.stdin.read(1)
                            else:
                                k3 = ""
                            key = {"A": "w", "B": "s", "C": "d", "D": "a"}.get(k3, key)
                finally:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old)
            except Exception:
                key = input("  > ").rstrip("\n")[:1].lower()
            k = key.lower()
            if k == "q":
                print("\n  You leave the festival early. The dark wins this time.")
                break
            nr, nc = r, c
            if k in ("w", "a", "s", "d"):
                nr += {"w": -1, "s": 1}.get(k, 0)
                nc += {"a": -1, "d": 1}.get(k, 0)
            elif k in ("\r", "\n", " "):
                grid = lit_cell(grid, r, c, size)
                night -= 1
                moves += 1
                continue
            else:
                continue
            r = max(0, min(size - 1, nr))
            c = max(0, min(size - 1, nc))
    finally:
        print(RESET + SHOWN, end="")


if __name__ == "__main__":
    main()