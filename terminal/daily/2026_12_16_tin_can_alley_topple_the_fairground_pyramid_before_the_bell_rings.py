# Daily Terminal Drop
# Date: 2026-12-16
# Title: Tin Can Alley: Topple the fairground pyramid before the bell rings

#!/usr/bin/env python3
"""Tin Can Alley: lob the fairground ball and topple the can pyramid."""

import math
import sys
import time

W, H = 48, 17          # columns, rows
GROUND = 16            # row of the packed earth
DT = 0.05
GRAV = 6.4
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GOLD = "\033[38;5;214m"
RED = "\033[38;5;203m"
SKY = "\033[38;5;117m"
GREEN = "\033[38;5;107m"

LEVELS = [
    ("Dusk Stall", 24, 3, 0.0, 5),
    ("Breeze Stall", 26, 4, 0.8, 5),
    ("Crosswind Shanty", 24, 4, -1.0, 5),
    ("Carnival Crown", 26, 5, 1.2, 6),
]

PAINT = {
    "O": GOLD + "O" + RESET,
    "*": RED + "*" + RESET,
    ".": DIM + "." + RESET,
    "=": GREEN + "=" + RESET,
    "C": SKY + "C" + RESET,
}


def pyramid(bx, n):
    cans = set()
    for level in range(n):
        for i in range(n - level):
            cans.add((bx + 2 * i + level, level))
    return cans


def paint(line):
    return "".join(PAINT.get(ch, ch) for ch in line)


def draw(cans, trail, ball, wind, level_idx, balls, score, note):
    name = LEVELS[level_idx][0]
    grid = [[" "] * W for _ in range(H)]
    for x in range(W):
        grid[GROUND][x] = "="
    grid[GROUND][0] = "C"
    for x, y in cans:
        if 0 <= y < GROUND - 1 and 0 <= x < W:
            grid[GROUND - 1 - y][x] = "O"
    for x, y in trail:
        if 0 <= y < GROUND - 1 and 0 <= x < W and grid[GROUND - 1 - y][x] == " ":
            grid[GROUND - 1 - y][x] = "."
    if ball is not None:
        x, y = ball
        if 0 <= y < GROUND - 1 and 0 <= x < W:
            grid[GROUND - 1 - y][x] = "*"

    arrow = ">" * max(1, int(round(abs(wind) * 2)))
    if wind < 0:
        arrow = arrow[::-1].replace(">", "<")
    head = (BOLD + "TIN CAN ALLEY" + RESET + DIM + "   stall %d/4  %s" % (level_idx + 1, name) + RESET
            + "   balls %d   score %d   wind %+0.1f %s" % (balls, score, wind, arrow))
    out = ["\033[H\033[J", head, ""]
    out.extend(paint("".join(row)) for row in grid)
    if note:
        out.append(note)
    out.append(DIM + "  type: angle power  (angle 5-85 deg, power 1-10, decimals ok)   q = quit" + RESET)
    sys.stdout.write("\n".join(out) + "\n")
    sys.stdout.flush()


def cascade(cans):
    """A can with no lower neighbour left tumbles off the plank."""
    fallen = set()
    while True:
        dropping = {c for c in cans
                    if c[1] > 0 and (c[0] - 1, c[1] - 1) not in cans
                    and (c[0] + 1, c[1] - 1) not in cans}
        if not dropping:
            break
        fallen |= dropping
        cans -= dropping
    return len(fallen)


def shoot(angle, power, wind, cans):
    rad = math.radians(angle)
    speed = power * 1.55
    vx, vy = speed * math.cos(rad), speed * math.sin(rad)
    px, py = 2.0, 1.0
    trail = []
    knocked = 0
    for _ in range(400):
        px += vx * DT
        vy -= GRAV * DT
        vx += wind * DT
        py += vy * DT
        cx, cy = int(round(px)), int(round(py))
        trail.append((cx, cy))
        if (cx, cy) in cans:
            cans.remove((cx, cy))
            knocked = 1
            break
        if py <= 0 or px >= W - 1 or py > 40:
            break
    return trail, knocked


def miss_note(trail, cans):
    if not cans:
        return "A clean miss."
    end_x = trail[-1][0]
    if end_x >= W - 2:
        return "The ball sails out of the lot."
    left = min(x for x, y in cans)
    right = max(x for x, y in cans)
    if end_x < left:
        return "Short by %d. The ball thuds in the dirt." % (left - end_x)
    if end_x > right:
        return "Long by %d. The ball rolls past the stall." % (end_x - right)
    return "Over the pile! The ball sails clean past."


def play():
    score = 0
    level_idx = 0
    name, bx, n, wind, balls = LEVELS[0]
    cans = pyramid(bx, n)
    note = "Topple every can on the plank. Read the wind flag, then call your shot."

    while True:
        draw(cans, [], None, wind, level_idx, balls, score, note)
        if not cans:
            score += 25 * balls
            level_idx += 1
            if level_idx >= len(LEVELS):
                print(BOLD + GOLD + "\nCarnival champion! Final score: %d" % score + RESET)
                return
            name, bx, n, wind, balls = LEVELS[level_idx]
            cans = pyramid(bx, n)
            note = "Fresh stall and fresh wind. Every spare ball is worth 25."
            continue
        if balls <= 0:
            print(BOLD + RED + "\nOut of balls. Final score: %d" % score + RESET)
            return

        raw = input("\n  angle power> ").strip().lower()
        if raw in ("q", "quit", "exit"):
            print("  The barker waves goodbye. Score: %d" % score)
            return
        parts = raw.replace(",", " ").split()
        if len(parts) != 2:
            note = "Give two numbers, for example: 45 8"
            continue
        try:
            angle, power = float(parts[0]), float(parts[1])
        except ValueError:
            note = "Numbers only. Try: 45 8"
            continue
        if not (5 <= angle <= 85) or not (1 <= power <= 10):
            note = "Angle 5 to 85, power 1 to 10."
            continue

        balls -= 1
        trail, knocked = shoot(angle, power, wind, cans)
        note = ""
        for i in range(2, len(trail) + 1, 2):
            draw(cans, trail[:i], trail[i - 1], wind, level_idx, balls, score, note)
            time.sleep(0.025)
        fell = cascade(cans) if knocked else 0
        gained = (knocked + fell) * 10
        score += gained
        if knocked + fell:
            note = "Clatter! %d can(s) down, +%d." % (knocked + fell, gained)
        else:
            note = miss_note(trail, cans)
        draw(cans, trail, None, wind, level_idx, balls, score, note)


def main():
    try:
        play()
    except (EOFError, KeyboardInterrupt):
        print("\n  The stall lamp dims.")


if __name__ == "__main__":
    main()
