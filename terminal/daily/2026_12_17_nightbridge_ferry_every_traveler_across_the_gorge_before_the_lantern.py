# Daily Terminal Drop
# Date: 2026-12-17
# Title: Nightbridge: Ferry every traveler across the gorge before the lantern gutters

#!/usr/bin/env python3
"""Nightbridge: ferry every traveler across the gorge before the lantern gutters."""

import heapq
import itertools
import sys

CLEAR = "\033[2J\033[H"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
AMBER = "\033[38;5;214m"
GOLD = "\033[38;5;221m"
WATER = "\033[38;5;68m"
STONE = "\033[38;5;244m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203m"

W, H = 56, 10

LEVELS = [
    ("The Cobweb Span", (1, 2, 4, 8)),
    ("Rotten Planks", (1, 3, 6, 10)),
    ("The Misty Falls", (2, 4, 7, 11, 15)),
    ("The Last Crossing", (1, 2, 5, 9, 13)),
]

PAINT = {"#": STONE + "#" + RESET, "=": AMBER + "=" + RESET,
         "~": WATER + "~" + RESET, "*": GOLD + "*" + RESET}


def optimal(times):
    """Shortest total time to move everyone from west to east (two cross, one returns)."""
    n = len(times)
    goal = (1 << n) - 1
    dist = {(0, 0): 0}
    pq = [(0, 0, 0)]
    while pq:
        d, mask, side = heapq.heappop(pq)
        if (mask, side) == (goal, 1):
            return d
        if d > dist.get((mask, side), 10 ** 9):
            continue
        if side == 0:
            avail = [i for i in range(n) if not mask & (1 << i)]
            nside = 1
        else:
            avail = [i for i in range(n) if mask & (1 << i)]
            nside = 0
        for k in (1, 2):
            for combo in itertools.combinations(avail, k):
                nm = mask
                for i in combo:
                    nm ^= 1 << i
                nd = d + max(times[i] for i in combo)
                if nd < dist.get((nm, nside), 10 ** 9):
                    dist[(nm, nside)] = nd
                    heapq.heappush(pq, (nd, nm, nside))
    return 99


def paint(line):
    return "".join(PAINT.get(ch, ch) for ch in line)


def art(lantern_east):
    grid = [[" "] * W for _ in range(H)]
    for y in range(5, H):
        for x in range(W):
            grid[y][x] = "~"
    for y in range(2, H):
        for x in range(0, 11):
            grid[y][x] = "#"
        for x in range(W - 11, W):
            grid[y][x] = "#"
    for y in (3, 4):
        for x in range(11, W - 11):
            grid[y][x] = "="
    grid[1][5 if not lantern_east else W - 6] = "*"
    return [paint("".join(row)) for row in grid]


def draw(times, east, lantern_east, level, elapsed, par, note):
    name = LEVELS[level][0]
    west_list = "  ".join("%d" % t for t in times if t not in east)
    east_list = "  ".join("%d" % t for t in times if t in east)
    head = (BOLD + "N I G H T B R I D G E" + RESET + DIM + "   stage %d/%d   %s"
            % (level + 1, len(LEVELS), name) + RESET)
    status = ("  time " + BOLD + "%d" % elapsed + RESET + " min   " + DIM
              + "par %d" % par + RESET + "   lantern: "
              + (BOLD + GOLD + "EAST" + RESET if lantern_east else BOLD + AMBER + "WEST" + RESET))
    banks = [BOLD + "  WEST BANK " + RESET + DIM + "| " + RESET
             + (GREEN + west_list + RESET if west_list else DIM + "-" + RESET),
             BOLD + "  EAST BANK " + RESET + DIM + "| " + RESET
             + (GREEN + east_list + RESET if east_list else DIM + "-" + RESET)]
    out = ["", head, status, ""] + banks + [""]
    out.extend("  " + row for row in art(lantern_east))
    out.append("")
    if note:
        out.append("  " + note)
    out.append(DIM + "  type two numbers to cross with the lantern (e.g. 1 8),"
               " one number to cross alone." + RESET)
    out.append(DIM + "  r = restart this crossing   q = quit" + RESET)
    sys.stdout.write("\n".join(out) + "\n")
    sys.stdout.flush()


def play_level(level):
    times = LEVELS[level][1]
    par = optimal(times)
    east = set()
    lantern_east = False
    elapsed = 0
    note = "Only one or two travelers may cross, and someone must carry the lantern back."
    while True:
        if len(east) == len(times):
            return elapsed, par
        draw(times, east, lantern_east, level, elapsed, par, note)
        try:
            raw = input("  crossing> ").strip().lower()
        except EOFError:
            print()
            return None
        if raw in ("q", "quit", "exit"):
            return "quit"
        if raw in ("r", "restart"):
            east, lantern_east, elapsed = set(), False, 0
            note = "Back to the west bank. Watch the clock."
            continue
        if raw in ("", "h", "help", "?"):
            note = "Say who walks, like: 1 8   (or 3 alone). The slowest one sets the pace."
            continue
        parts = raw.replace(",", " ").split()
        if len(parts) not in (1, 2):
            note = "One or two travelers only."
            continue
        try:
            chosen = [int(p) for p in parts]
        except ValueError:
            note = "Numbers only: the crossing times printed on the bank."
            continue
        if len(set(chosen)) != len(chosen):
            note = "Two different travelers, please."
            continue
        if any(c not in times for c in chosen):
            note = "No one with that time is waiting here."
            continue
        side_ok = all((c in east) == lantern_east for c in chosen)
        if not side_ok:
            note = "The lantern is on the %s bank." % ("east" if lantern_east else "west")
            continue
        for c in chosen:
            east.discard(c) if lantern_east else east.add(c)
        lantern_east = not lantern_east
        span = max(chosen)
        elapsed += span
        who = " and ".join(str(c) for c in chosen)
        if len(chosen) == 1:
            note = "%s crosses alone with the lantern. +%d min." % (who, span)
        else:
            note = "%s cross together, the lantern swinging between them. +%d min." % (who, span)


def main():
    if sys.stdout.isatty():
        sys.stdout.write(CLEAR)
    print(BOLD + GOLD + "  NIGHTBRIDGE" + RESET)
    print(DIM + "  A gorge, a rope-and-plank bridge, and one guttering lantern." + RESET)
    print(DIM + "  Move every traveler from the west bank to the east bank." + RESET)
    print(DIM + "  One or two cross at a time, at the pace of the slower one." + RESET)
    print(DIM + "  Someone always brings the lantern back." + RESET)
    print()
    total_par = 0
    total_time = 0
    for level in range(len(LEVELS)):
        result = play_level(level)
        if result is None or result == "quit":
            print(DIM + "  The lantern dims. Farewell for tonight." + RESET)
            return
        got, par = result
        total_time += got
        total_par += par
        name = LEVELS[level][0]
        if got <= par:
            print(GREEN + BOLD + "  %s: everyone across in %d min, right on the par of %d."
                  % (name, got, par) + RESET)
        else:
            print(AMBER + "  %s: everyone across in %d min (par was %d)."
                  % (name, got, par) + RESET)
        if level + 1 < len(LEVELS):
            print(DIM + "  A cold wind rises for the next crossing." + RESET)
    print()
    print(BOLD + GOLD + "  All four crossings done. Total time %d min against a par of %d."
          % (total_time, total_par) + RESET)
    if total_time <= total_par:
        print(GOLD + "  You matched the lantern's own best line. The bridge keeps your name."
              + RESET)
    else:
        print(DIM + "  The lantern is out, but everyone is safe." + RESET)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, BrokenPipeError):
        print("\nThe lantern goes dark.")
