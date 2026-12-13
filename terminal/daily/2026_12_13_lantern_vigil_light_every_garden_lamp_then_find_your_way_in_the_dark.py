# Daily Terminal Drop
# Date: 2026-12-13
# Title: Lantern Vigil: Light every garden lamp, then find your way in the dark from memory

#!/usr/bin/env python3
"""Lantern Vigil: the garden lights go dark, and you walk from memory."""

import random
import sys

CLEAR = "\033[2J\033[H"
SHOW = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

GRASS = "\033[38;5;34m"
LAMP = "\033[38;5;226m"
STONE = "\033[38;5;250m"
YOU = "\033[38;5;208m"
WELL = "\033[38;5;51m"
BAD = "\033[38;5;196m"

LEVELS = [
    (7, 9, 4, 6),
    (8, 12, 6, 8),
    (9, 14, 8, 10),
]

MOVES = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}
ARROWS = {"\x1b[A": "w", "\x1b[B": "s", "\x1b[C": "d", "\x1b[D": "a"}


def make_board(level):
    rows, cols, lamps, stones = level
    seen = set()
    while True:
        grid = [["." for _ in range(cols)] for _ in range(rows)]
        spots = [(r, c) for r in range(rows) for c in range(cols)]
        random.shuffle(spots)
        start = spots.pop()
        lamps_pos = [spots.pop() for _ in range(lamps)]
        stones_pos = [spots.pop() for _ in range(stones)]
        well = spots.pop()
        lamps_set = set(lamps_pos)
        stones_set = set(stones_pos)
        # the well must be reachable around stones: flood fill from start
        blocked = stones_set
        stack = [start]
        vis = {start}
        while stack:
            r, c = stack.pop()
            for dr, dc in MOVES.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in blocked and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    stack.append((nr, nc))
        if all(p in vis for p in lamps_set) and well in vis:
            return grid, start, lamps_set, stones_set, well, vis


def render(rows, cols, lamps_set, stones_set, well, pos, dark, visited):
    out = [CLEAR]
    for r in range(rows):
        line = []
        for c in range(cols):
            p = (r, c)
            if p == pos:
                line.append(YOU + "@" + SHOW)
            elif p == well and p in visited:
                line.append(WELL + "O" + SHOW)
            elif p in lamps_set and (not dark or p in visited):
                line.append(LAMP + "*" + SHOW)
            elif p in stones_set and (not dark or p in visited):
                line.append(STONE + "#" + SHOW)
            elif p in visited:
                line.append(DIM + GRASS + "," + SHOW)
            else:
                line.append(GRASS + "." + SHOW)
        out.append(" ".join(line))
    out.append("")
    if dark:
        out.append(BOLD + "NIGHT: the lamps are out. Walk from memory." + SHOW)
    else:
        out.append("Study the garden... then lights out!")
    return "\n".join(out)


def press():
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            ch += sys.stdin.read(2)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def play_level(level, score):
    rows, cols, lamps, stones = level
    grid, start, lamps_set, stones_set, well, vis = make_board(level)
    pos = start
    visited = {start}
    remaining = set(lamps_set)
    print(render(rows, cols, lamps_set, stones_set, well, pos, False, visited))
    print("Lamps: %d. Press any key when ready..." % len(remaining))
    press()
    dark = True
    steps = 0
    while True:
        print(render(rows, cols, lamps_set, stones_set, well, pos, dark, visited))
        print("Lamps left: %d  Steps: %d  Score: %d" % (len(remaining), steps, score))
        print("Move with w a s d (q = quit).")
        ch = press()
        ch = ARROWS.get(ch, ch)
        if ch == "q":
            print("Goodnight, gardener. Score: %d" % score)
            return None
        if ch not in MOVES:
            continue
        nr, nc = pos[0] + MOVES[ch][0], pos[1] + MOVES[ch][1]
        if not (0 <= nr < rows and 0 <= nc < cols):
            continue
        steps += 1
        pos = (nr, nc)
        visited.add(pos)
        if pos in remaining:
            remaining.remove(pos)
            score += 10
        if pos in stones_set:
            print(render(rows, cols, lamps_set, stones_set, well, pos, True, visited))
            print(BAD + "A stone! You drop the lantern. Level lost." + SHOW)
            press()
            return score
        if not remaining and pos == well:
            score += 25 + max(0, lamps * 3 - steps)
            print(render(rows, cols, lamps_set, stones_set, well, pos, True, visited))
            print(BOLD + "The well glows. Garden relit! +%d" % (25 + max(0, lamps * 3 - steps)) + SHOW)
            press()
            return score
        if not remaining and pos != well:
            print(render(rows, cols, lamps_set, stones_set, well, pos, True, visited))
            print(BOLD + "All lamps lit -- now find the well O from memory." + SHOW)


def main():
    print(BOLD + "LANTERN VIGIL" + SHOW)
    print("You light the garden lamps at dusk. Then the lights fail,")
    print("and you must reach every lamp and the old well from memory.")
    print("Stones bump you and end the level. Arrows or w a s d. q quits.")
    score = 0
    for i, level in enumerate(LEVELS, 1):
        print(BOLD + "\n-- Level %d --" % i + SHOW)
        result = play_level(level, score)
        if result is None:
            return
        score = result
    print(BOLD + "\nAll gardens relit! Final score: %d" % score + SHOW)


if __name__ == "__main__":
    main()
