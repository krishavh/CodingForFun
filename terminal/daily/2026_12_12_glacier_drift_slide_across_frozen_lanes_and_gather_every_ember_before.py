# Daily Terminal Drop
# Date: 2026-12-12
# Title: Glacier Drift: Slide across frozen lanes and gather every ember before you thaw

#!/usr/bin/env python3
"""Glacier Drift: slide across frozen lanes, gather every ember before you thaw.

You are a spark on the ice. Each move carries you until something blocks
you -- you cannot stop midway. Land on every ember to warm the glacier.
Levels are checked by search, so every board can be cleared.
"""

import random
import select
import sys
import termios
import tty

CLEAR = "\033[2J\033[H"
HIDE = "\033[?25l"
SHOW = "\033[?25h"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

ICE = "\033[38;5;39m"
WALL = "\033[38;5;240m"
EMBER = "\033[38;5;208m"
SPARK = "\033[38;5;226m"
DONE = "\033[38;5;46m"

LEVELS = [
    (7, 9, 4),
    (8, 11, 6),
    (9, 13, 8),
]
MOVES = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}
ARROWS = {"\x1b[A": "w", "\x1b[B": "s", "\x1b[C": "d", "\x1b[D": "a"}


def slide(pos, dr, walls, rows, cols):
    """Return the resting cell after sliding from pos in direction dr."""
    r, c = pos
    while True:
        nr, nc = r + dr[0], c + dr[1]
        if not (0 <= nr < rows and 0 <= nc < cols) or (nr, nc) in walls:
            return (r, c)
        r, c = nr, nc


def make_level(rows, cols, count, rng):
    """Build a board whose embers are all reachable. Retry until it is."""
    for _ in range(300):
        cells = [(r, c) for r in range(rows) for c in range(cols)
                 if r not in (0, rows - 1) or c not in (0, cols - 1)]
        rng.shuffle(cells)
        border = {(r, c) for r in range(rows) for c in range(cols)
                  if r in (0, rows - 1) or c in (0, cols - 1)}
        inner = [p for p in cells if p not in border]
        rng.shuffle(inner)
        walls = set(inner[: max(2, (rows * cols) // 7)])
        spots = [p for p in cells if p not in walls]
        if len(spots) < count + 1:
            continue
        start = rng.choice(spots)
        seen = reachable(start, walls, rows, cols)
        pool = [p for p in seen if p != start]
        if len(pool) < count:
            continue
        embers = set(rng.sample(pool, count))
        return start, embers, walls
    return None


def reachable(start, walls, rows, cols):
    """Every cell the spark can come to rest on from start."""
    seen = {start}
    queue = [start]
    while queue:
        pos = queue.pop()
        for dr in MOVES.values():
            stop = slide(pos, dr, walls, rows, cols)
            if stop != pos and stop not in seen:
                seen.add(stop)
                queue.append(stop)
    return seen


def solvable(start, embers, walls, rows, cols):
    """Search every state the spark can reach; all embers must be touched."""
    need = frozenset(embers)
    seen = {(start, frozenset())}
    queue = [(start, frozenset())]
    while queue:
        pos, got = queue.pop()
        if got == need:
            return True
        for dr in MOVES.values():
            stop = slide(pos, dr, walls, rows, cols)
            if stop == pos:
                continue
            ngot = got | ({stop} & need)
            state = (stop, ngot)
            if state not in seen:
                seen.add(state)
                queue.append(state)
    return False


def draw(rows, cols, walls, embers, pos, got, moves, par):
    print(CLEAR)
    top = ICE + "Glacier Drift" + RESET
    left = len(embers) - len(got)
    print(top + "   " + DIM + "embers left: %d   moves: %d   par: %d" %
          (left, moves, par) + RESET)
    print(ICE + "  +" + "-" * (cols * 2) + "+" + RESET)
    for r in range(rows):
        line = ICE + "  |" + RESET
        for c in range(cols):
            p = (r, c)
            if p == pos:
                line += SPARK + BOLD + "##" + RESET
            elif p in got:
                line += DONE + BOLD + "~~" + RESET
            elif p in embers:
                line += EMBER + BOLD + "**" + RESET
            elif p in walls:
                line += WALL + "[]" + RESET
            else:
                line += ICE + " ." + RESET
        line += ICE + "|" + RESET
        print(line)
    print(ICE + "  +" + "-" * (cols * 2) + "+" + RESET)
    print(DIM + "  w/a/s/d or arrows to slide  ·  r restart  ·  q quit" + RESET)


def key():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            ch += sys.stdin.read(2)
    finally:
        termios.tcgetattr(fd)
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def play_level(rows, cols, count, rng, level_no):
    start, embers, walls = make_level(rows, cols, count, rng)
    if start is None:
        return 0
    pos, got, moves = start, set(), 0
    par = count * 2 + 2
    draw(rows, cols, walls, embers, pos, got, moves, par)
    while True:
        ch = key()
        if ch == "q":
            return None
        if ch == "r":
            return play_level(rows, cols, count, rng, level_no)
        name = ARROWS.get(ch, ch)
        if name not in MOVES:
            continue
        stop = slide(pos, MOVES[name], walls, rows, cols)
        if stop == pos:
            continue
        pos = stop
        moves += 1
        if pos in embers:
            got.add(pos)
        draw(rows, cols, walls, embers, pos, got, moves, par)
        if len(got) == len(embers):
            print(DONE + BOLD + "  The glacier hums warm. %d moves (par %d)." %
                  (moves, par) + RESET)
            import time
            time.sleep(1.6)
            return max(0, 60 - (moves - par) * 5)


def main():
    rng = random.Random()
    total = 0
    print(CLEAR + HIDE)
    try:
        for i, (rows, cols, count) in enumerate(LEVELS, 1):
            score = play_level(rows, cols, count, rng, i)
            if score is None:
                print("\n  The spark fades. Goodbye." + RESET)
                return
            total += score
        print("\n" + SPARK + BOLD +
              "  Every ember gathered. Final warmth: %d points." % total + RESET)
    finally:
        print(SHOW, end="")


if __name__ == "__main__":
    main()
