# Daily Terminal Drop
# Date: 2026-12-21
# Title: Sky Lantern: Lob firework shells over the rooftops before midnight: Rooftop Mortar

# Daily Terminal Drop
# Date: 2026-12-21
# Title: Sky Lantern: Lob firework shells over the rooftops to light every lantern before midnight

#!/usr/bin/env python3
"""Sky Lantern: aim the rooftop mortar, mind the wind, and light every lantern before midnight."""

import math
import os
import random
import sys
import time

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
SLATE = "\033[38;5;244m"
BLUE = "\033[38;5;75m"
GOLD = "\033[38;5;221m"
AMBER = "\033[38;5;214m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203]"
VIOLET = "\033[38;5;141m"

H = 14
W = 46
GROUND = H - 1
SPEED = 0.16
GRAV = 0.06
SUB = 6
WALL = "#"
LIT = "*"
LANTERN = "L"
TRAIL = "."
BOMB = "o"

SKYLINES = [
    {
        "name": "Old Town Roofs",
        "buildings": [(10, 4, 7), (16, 3, 5), (21, 4, 9), (27, 5, 4), (34, 4, 8), (40, 4, 6)],
        "lamps": [13, 24, 31],
    },
    {
        "name": "Clocktower Row",
        "buildings": [(9, 5, 5), (17, 3, 10), (22, 4, 6), (28, 3, 11), (33, 5, 7), (40, 3, 4)],
        "lamps": [11, 19, 28],
    },
    {
        "name": "The Long Terrace",
        "buildings": [(8, 4, 9), (14, 3, 4), (19, 5, 11), (26, 3, 6), (31, 4, 10), (37, 5, 5)],
        "lamps": [9, 16, 23],
    },
]


def clear():
    sys.stdout.write("\033[2J\033[H")


def banner():
    print(SLATE + "  ---------------------------------------------" + RESET)
    print(GOLD + BOLD + "   S K Y   L A N T E R N" + RESET)
    print(AMBER + "   Light every lantern before midnight." + RESET)
    print(SLATE + "  ---------------------------------------------\n" + RESET)


def build(spec):
    grid = [[" "] * W for _ in range(H)]
    for x in range(W):
        grid[GROUND][x] = "="
    for x0, w, h in spec["buildings"]:
        for y in range(GROUND - h, GROUND):
            for x in range(x0, min(x0 + w, W)):
                grid[y][x] = WALL
    for lx in spec["lamps"]:
        for x0, w, h in spec["buildings"]:
            if x0 <= lx < x0 + w:
                grid[GROUND - h - 1][lx] = LANTERN
                break
    return grid


def wind_label(wind):
    n = round(wind / 0.004)
    if n == 0:
        return "calm"
    if n > 0:
        return ">" * n + " east"
    return "<" * (-n) + " west"


def draw(grid, trail, name, shots, wind, bomb=None, status=""):
    glow = lantern_glow(grid)
    clear()
    banner()
    print(BLUE + f"  {name}" + RESET + SLATE + f"   shells left: {shots}" + RESET
          + DIM + f"   wind: {wind_label(wind)}" + RESET)
    print()
    for y in range(H):
        out = []
        for x in range(W):
            ch = grid[y][x]
            if bomb is not None and y == int(bomb[1]) and x == int(bomb[0]):
                out.append(GOLD + BOLD + "*" + RESET)
            elif ch == WALL:
                out.append(SLATE + "#" + RESET)
            elif ch == LANTERN:
                out.append(GOLD + "L" + RESET)
            elif ch == LIT:
                out.append(GREEN + "L" + RESET)
            elif ch == "=":
                out.append(SLATE + "=" + RESET)
            elif (x, y) in trail:
                out.append(DIM + "." + RESET)
            elif ch == " " and (x, y) in glow:
                out.append(DIM + GOLD + "." + RESET)
            else:
                out.append(" ")
        print("  " + "".join(out))
    print(AMBER + "  /\\" + RESET + SLATE + " mortar at the left" + RESET)
    if status:
        print("\n  " + status)
    print(SLATE + "\n  Type angle and power (for example: 45 8).  q quits." + RESET)


def lantern_glow(grid):
    """Every cell that sits inside some lantern's glow (the lantern and its ring)."""
    glow = {}
    for y in range(H):
        for x in range(W):
            if grid[y][x] == LANTERN:
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        gx, gy = x + dx, y + dy
                        if 0 <= gx < W and 0 <= gy < GROUND and grid[gy][gx] != WALL:
                            glow.setdefault((gx, gy), (x, y))
    return glow


def fire(grid, trail, angle, power, wind):
    """Fly a shell. Returns (outcome, where, new_trail, lit_cell)."""
    ang = math.radians(angle)
    x = 2.0
    y = float(GROUND - 1)
    vx = math.cos(ang) * power * SPEED
    vy = -math.sin(ang) * power * SPEED
    glow = lantern_glow(grid)
    tty = sys.stdout.isatty()
    while True:
        vx += wind
        vy += GRAV
        for _ in range(SUB):
            x += vx / SUB
            y += vy / SUB
            ix, iy = int(x), int(y)
            if iy >= GROUND:
                return "ground", ix, trail, None
            if 0 <= iy < H and 0 <= ix < W:
                cell = grid[iy][ix]
                if cell == WALL:
                    trail.add((ix, iy))
                    return "roof", ix, trail, None
                if (ix, iy) in glow:
                    lx, ly = glow[(ix, iy)]
                    trail.add((ix, iy))
                    return "lantern", ix, trail, (lx, ly)
                if cell != "=":
                    trail.add((ix, iy))
        if tty:
            draw(grid, trail, "", 0, 0.0, (x, y))
            time.sleep(0.025)
        if x < -1 or x > W + 1 or y > H or y < -40:
            return "sky", int(x), trail, None


def ask():
    while True:
        try:
            line = input("\n  angle power > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return None
        if line in ("q", "quit", "exit"):
            return None
        parts = line.replace(",", " ").split()
        if len(parts) != 2:
            print(AMBER + "  Two numbers please: angle then power." + RESET)
            continue
        try:
            angle, power = int(parts[0]), int(parts[1])
        except ValueError:
            print(AMBER + "  Numbers only: angle 10-80, power 1-10." + RESET)
            continue
        if not (10 <= angle <= 80 and 1 <= power <= 10):
            print(AMBER + "  Angle 10-80, power 1-10." + RESET)
            continue
        return angle, power


def run_skyline(spec, index, total):
    shots = 5
    while True:
        grid = build(spec)
        trail = set()
        wind = random.choice([-2, -1, 0, 1, 2]) * 0.004
        print(AMBER + f"\n  Terrace {index + 1} of {total}: {spec['name']}" + RESET)
        draw(grid, trail, spec["name"], shots, wind)
        while shots > 0:
            left = sum(row.count(LANTERN) for row in grid)
            if left == 0:
                break
            pick = ask()
            if pick is None:
                return False
            angle, power = pick
            wind = random.choice([-2, -1, 0, 1, 2]) * 0.004
            outcome, where, trail, lamp = fire(grid, trail, angle, power, wind)
            shots -= 1
            if outcome == "lantern":
                lx, ly = lamp
                grid[ly][lx] = LIT
                status = GREEN + "  The lantern blooms gold!" + RESET
            elif outcome == "roof":
                status = AMBER + f"  The shell struck the eaves near column {where}." + RESET
            elif outcome == "sky":
                status = AMBER + "  The shell sailed off into the dark." + RESET
            else:
                status = AMBER + f"  The shell fell to the stones near column {where}." + RESET
            if sum(row.count(LANTERN) for row in grid) == 0:
                draw(grid, trail, spec["name"], shots, wind, status=status)
                print(GREEN + BOLD + "\n  Every lantern on this terrace is alight." + RESET)
                return True
            draw(grid, trail, spec["name"], shots, wind, status=status)
        if sum(row.count(LANTERN) for row in grid) == 0:
            return True
        print(RED + "\n  Midnight caught you. The terrace goes dark again." + RESET)
        try:
            again = input("  Try this terrace again? (y/n) > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return False
        if again.startswith("n"):
            return False


def main():
    clear()
    banner()
    print("  A mortar on the left of each rooftop street can throw firework shells.")
    print("  Each turn you pick an angle (10-80) and a power (1-10).")
    print("  The wind shifts every shell, and it is shown before you aim.")
    print("  A shell lights a lantern if it passes through the lantern or the ring of glow around it.")
    print("  Roofs and the ground stop a shell. Five shells per terrace. Three terraces.")
    print(SLATE + "\n  Press enter to light the fuse." + RESET)
    try:
        sys.stdin.readline()
    except (EOFError, KeyboardInterrupt):
        return
    for i, spec in enumerate(SKYLINES):
        ok = run_skyline(spec, i, len(SKYLINES))
        if not ok:
            print(AMBER + "\n  The rest of the night stays dark. Come back at dusk.\n" + RESET)
            return
    print(GOLD + BOLD + "\n  All three terraces glow. The skyline holds its breath for midnight.\n" + RESET)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as exc:
        print(RED + f"  The mortar jammed: {exc}" + RESET)
        sys.exit(1)
