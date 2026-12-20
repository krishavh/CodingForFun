# Daily Terminal Drop
# Date: 2026-12-20
# Title: Cobalt Quay: Shove the crates onto the weigh plates before the tide turns: Dockside Crate Push

#!/usr/bin/env python3
"""Cobalt Quay: shove the cargo crates onto the weigh plates before the tide turns."""

import os
import random
import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
SLATE = "\033[38;5;244m"
BLUE = "\033[38;5;75m"
GOLD = "\033[38;5;221m"
AMBER = "\033[38;5;214m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203m"

WALL = "#"
FLOOR = " "
PLATE = "o"
CRATE = "$"
LOADED = "*"
DOCKER = "@"
STAND = "+"

LEVELS = [
    [
        "########",
        "#      #",
        "#  ##  #",
        "# o$o  #",
        "# @ $  #",
        "#      #",
        "########",
    ],
    [
        "#########",
        "#  #    #",
        "#  $  o #",
        "#  #    #",
        "#  @### #",
        "#   $ o #",
        "#########",
    ],
    [
        "#########",
        "#   o   #",
        "# $ # $ #",
        "#   @   #",
        "#  o    #",
        "#       #",
        "#########",
    ],
    [
        "#########",
        "#   #   #",
        "# $ o $ #",
        "#   #   #",
        "#  o@   #",
        "#########",
    ],
    [
        "####",
        "# o#",
        "#  ###",
        "#*@  #",
        "#  $ #",
        "#  ###",
        "####",
    ],
]

DIRS = {"w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0)}


def clear():
    sys.stdout.write("\033[2J\033[H")


def banner():
    print(SLATE + "  -------------------------------------------" + RESET)
    print(GOLD + BOLD + "   C O B A L T   Q U A Y" + RESET)
    print(AMBER + "   Shove every crate onto a weigh plate." + RESET)
    print(SLATE + "  -------------------------------------------\n" + RESET)


def parse(rows):
    grid = [list(r.ljust(max(len(r) for r in rows))) for r in rows]
    return grid


def is_done(grid):
    for row in grid:
        if CRATE in row:
            return False
    return True


def draw(grid, level, moves, pushes):
    clear()
    banner()
    print(BLUE + f"  Berth {level + 1} of {len(LEVELS)}" + RESET
          + SLATE + f"   moves {moves}   pushes {pushes}" + RESET)
    print()
    for row in grid:
        out = []
        for ch in row:
            if ch == WALL:
                out.append(SLATE + "##" + RESET)
            elif ch == PLATE:
                out.append(BLUE + "oo" + RESET)
            elif ch == CRATE:
                out.append(GOLD + "[]" + RESET)
            elif ch == LOADED:
                out.append(GREEN + "[]" + RESET)
            elif ch == DOCKER:
                out.append(AMBER + "@ " + RESET)
            elif ch == STAND:
                out.append(AMBER + "@ " + RESET)
            else:
                out.append("  ")
        print("  " + "".join(out))
    print()
    print(SLATE + "  w a s d or arrows: move   z: undo   r: berth   q: quit" + RESET)


def find_docker(grid):
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in (DOCKER, STAND):
                return x, y
    return None


def read_key():
    """One key from a real terminal; a whole line when input is piped."""
    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            raise EOFError
        return line.strip().lower()
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            nxt = sys.stdin.read(2)
            return {"[A": "w", "[B": "s", "[C": "d", "[D": "a"}.get(nxt, "")
        return ch.lower()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def play_level(rows, level_no):
    grid = parse(rows)
    history = []
    moves = 0
    pushes = 0
    while True:
        draw(grid, level_no, moves, pushes)
        if is_done(grid):
            return True, moves, pushes
        try:
            key = read_key()
        except (EOFError, KeyboardInterrupt):
            print()
            return False, moves, pushes
        if key in ("q", "\x03"):
            return False, moves, pushes
        if key == "r":
            return play_level(rows, level_no)
        if key == "z":
            if history:
                grid, moves, pushes = history.pop()
            continue
        if key not in DIRS:
            continue
        dx, dy = DIRS[key]
        pos = find_docker(grid)
        if pos is None:
            continue
        x, y = pos
        nx, ny = x + dx, y + dy
        if not (0 <= ny < len(grid) and 0 <= nx < len(grid[0])):
            continue
        target = grid[ny][nx]
        if target == WALL:
            continue
        if target in (CRATE, LOADED):
            bx, by = nx + dx, ny + dy
            if not (0 <= by < len(grid) and 0 <= bx < len(grid[0])):
                continue
            if grid[by][bx] in (WALL, CRATE, LOADED):
                continue
            history.append(([r[:] for r in grid], moves, pushes))
            grid[by][bx] = LOADED if grid[by][bx] == PLATE else CRATE
            grid[ny][nx] = STAND if target == LOADED else DOCKER
            grid[y][x] = PLATE if grid[y][x] == STAND else FLOOR
            moves += 1
            pushes += 1
        else:
            history.append(([r[:] for r in grid], moves, pushes))
            grid[ny][nx] = STAND if target == PLATE else DOCKER
            grid[y][x] = PLATE if grid[y][x] == STAND else FLOOR
            moves += 1


def outro(won, moves, pushes, level_no):
    clear()
    banner()
    if won:
        print(GREEN + BOLD + "  The crates sit square on the plates." + RESET)
        print(f"  Berth {level_no + 1} cleared in {moves} moves and {pushes} pushes.\n")
    else:
        print(AMBER + "  A quiet departure. The quay waits for you.\n" + RESET)


def main():
    clear()
    banner()
    print("  Every crate must rest on a weigh plate (oo).")
    print("  Push a crate by stepping into it. It stops at walls and other crates.")
    print("  You cannot pull. To fix a push, press z.\n")
    print(SLATE + "  Press enter to open the quay gates." + RESET)
    try:
        sys.stdin.readline()
    except (EOFError, KeyboardInterrupt):
        return
    total = 0
    for i, rows in enumerate(LEVELS):
        won, moves, pushes = play_level(rows, i)
        outro(won, moves, pushes, i)
        if not won:
            return
        total += moves
    print(GOLD + "  All berths cleared." + RESET)
    print(f"  Total moves: {total}. The tide comes in with the same perfect rhythm.\n")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as exc:
        print(RED + f"  The tug bumped the pier: {exc}" + RESET)
        sys.exit(1)
