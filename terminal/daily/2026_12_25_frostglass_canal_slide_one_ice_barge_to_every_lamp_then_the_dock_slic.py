# Daily Terminal Drop
# Date: 2026-12-25
# Title: Frostglass Canal: Slide one ice-barge to every lamp, then the dock: Slick Rink

# Daily Terminal Drop
# Date: 2026-12-25
# Title: Frostglass Canal: Slide one ice-barge to every lamp, then the dock: Slick Rink

#!/usr/bin/env python3
"""Frostglass Canal: the barge never stops on glass; it slides until rock, grip or a lamp halts it."""

import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[38;5;81m"
ICE = "\033[38;5;159m"
GOLD = "\033[38;5;221m"
AMBER = "\033[38;5;214m"
GREEN = "\033[38;5;107m"
SLATE = "\033[38;5;244m"
RED = "\033[38;5;203m"

if not sys.stdout.isatty():
    RESET = BOLD = DIM = CYAN = ICE = GOLD = AMBER = GREEN = SLATE = RED = ""

WALL = "#"
ICE_T = "."
GRIP = "~"
LAMP = "*"
DOCK = "D"

LEVELS = [
    ("First thaw", 8, """
#######
#*....#
#.....#
##..*D#
#S~...#
##..~##
#######
"""),
    ("Grip stones", 9, """
#######
#..#.##
#S.*.##
##*##.#
#..~.D#
#..~..#
#######
"""),
    ("Black ice", 10, """
#######
#.S..~#
#D#~..#
###.#.#
#.....#
#*..*##
#######
"""),
    ("Long glide", 12, """
#######
#.#.D.#
#~.*..#
##S#..#
#..*#~#
#.....#
#######
"""),
    ("Frostglass run", 15, """
#######
#S*#..#
#..D#*#
#.##.~#
#~.*#.#
#.#...#
#######
"""),
]

DIRS = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}
ARROWS = {"A": (-1, 0), "B": (1, 0), "C": (0, 1), "D": (0, -1)}


class Level:
    def __init__(self, rows):
        rows = rows.strip("\n").split("\n") if isinstance(rows, str) else rows
        self.grid = [list(r) for r in rows]
        self.h = len(self.grid)
        self.w = len(self.grid[0])
        self.player = (0, 0)
        self.lamps = set()
        for r in range(self.h):
            for c in range(self.w):
                ch = self.grid[r][c]
                if ch == "S":
                    self.player = (r, c)
                    self.grid[r][c] = ICE_T
                elif ch == LAMP:
                    self.lamps.add((r, c))
        self.left = len(self.lamps)
        self.moves = 0
        self.sliding = False

    def blocked(self, r, c):
        return not (0 <= r < self.h and 0 <= c < self.w) or self.grid[r][c] == WALL

    def slide(self, dr, dc):
        r, c = self.player
        moved = False
        while True:
            nr, nc = r + dr, c + dc
            if self.blocked(nr, nc):
                break
            r, c = nr, nc
            moved = True
            ch = self.grid[r][c]
            if ch == LAMP:
                self.lamps.discard((r, c))
                self.grid[r][c] = ICE_T
                self.left = len(self.lamps)
                break
            if ch == GRIP:
                break
            if ch == DOCK and self.left == 0:
                break
        if moved:
            self.moves += 1
        self.player = (r, c)
        return moved

    def won(self):
        return self.left == 0 and self.grid[self.player[0]][self.player[1]] == DOCK


def draw(level, title, par, index, total):
    grid = level.grid
    lines = []
    lines.append("")
    lines.append(f"  {BOLD}{CYAN}FROSTGLASS CANAL{RESET}  {DIM}|{RESET}  {gold(title)}  {DIM}({index + 1}/{total}){RESET}")
    lines.append(f"  {DIM}slide till rock, grip or a lamp stops you; light them all, then the dock{RESET}")
    lines.append("")
    for r in range(level.h):
        row = []
        for c in range(level.w):
            ch = grid[r][c]
            if (r, c) == level.player:
                row.append(f"{BOLD}{AMBER}@{RESET} ")
                continue
            if ch == WALL:
                row.append(f"{DIM}{SLATE}#{RESET} ")
            elif ch == GRIP:
                row.append(f"{CYAN}~{RESET} ")
            elif ch == LAMP:
                row.append(f"{BOLD}{GOLD}*{RESET} ")
            elif ch == DOCK:
                row.append(f"{BOLD}{GREEN}D{RESET} ")
            else:
                row.append(f"{DIM}{ICE}.{RESET} ")
        lines.append("    " + "".join(row))
    lines.append("")
    lamps = f"{GOLD}lamps left {level.left}{RESET}" if level.left else f"{GREEN}all lamps lit{RESET}"
    lines.append(f"  {lamps}   {DIM}slides {level.moves}  (par {par}){RESET}")
    lines.append(f"  {DIM}WASD or arrows to glide, R reset, Q quit{RESET}")
    lines.append("")
    return "\n".join(lines)


def gold(text):
    return f"{GOLD}{text}{RESET}"


def read_key():
    line = sys.stdin.readline()
    if line == "":
        return None
    line = line.strip()
    if not line:
        return ""
    if line.startswith("\x1b") or line.startswith("["):
        for ch in line:
            if ch.upper() in ARROWS:
                return ch.upper()
    return line[0].lower()


def play_level(rows, title, par, index, total):
    level = Level(rows)
    while True:
        print(draw(level, title, par, index, total))
        if level.won():
            stars = "***" if level.moves <= par else ("**" if level.moves <= par + 2 else "*")
            print(f"  {BOLD}{GREEN}The barge docks. {title} is done.{RESET}  {GOLD}{stars}{RESET}  "
                  f"{DIM}slides {level.moves} / par {par}{RESET}")
            print(f"  {DIM}Press Enter for the next channel, R to slide again, Q to leave.{RESET}\n")
            key = read_key()
            if key is None or key == "q":
                return "quit"
            if key == "r":
                level = Level(rows)
                continue
            return "next"
        key = read_key()
        if key is None or key == "q":
            return "quit"
        if key == "r":
            level = Level(rows)
            continue
        if key == "h":
            print(f"  {DIM}help: WASD / arrows move. ~ stops you. * stops you and lights. D is the dock.{RESET}")
            continue
        if key in DIRS:
            level.slide(*DIRS[key])
        elif key == "":
            continue


def main():
    print(f"\n  {BOLD}{CYAN}FROSTGLASS CANAL{RESET}")
    print(f"  {DIM}A sled barge on frozen water. It cannot stop on the glass.{RESET}")
    print(f"  {DIM}Rock, grip stones (~) and lamps (*) halt it. Light every lamp, reach the dock (D).{RESET}")
    print(f"  {DIM}Five channels, five pars. Take your time.{RESET}")
    total = len(LEVELS)
    for i, (title, par, rows) in enumerate(LEVELS):
        res = play_level(rows, title, par, i, total)
        if res == "quit":
            print(f"\n  {DIM}The canal darkens. Fair skating, courier.{RESET}\n")
            return
    print(f"\n  {BOLD}{GOLD}All five channels lit.{RESET}  {DIM}The Frozen Ferry salutes you.{RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n  {DIM}Goodbye.{RESET}\n")
