# Daily Terminal Drop
# Date: 2026-12-29
# Title: Tramyard: Slide the parked carriages so the red night tram reaches the gate

#!/usr/bin/env python3
"""TRAMYARD - slide parked carriages to clear the red night tram.

The night tram (X) sits in a crowded depot and must reach the gate on
the right side of row 2. Other carriages (A, B, C ...) are parked nose
to tail across the yard. A carriage only slides along its own line:
a flat one left or right, an upright one up or down. It cannot turn,
and it cannot leave the yard.

  move format:  <car> <direction> [cells]     e.g.  b r 2   or  dr
                directions: l r u d
  u   undo the last move        r   new random yard
  ?   show the rules again      q   leave the depot

Solve a yard, and a fresh one rolls in. The shortest way is printed
when the tram passes the gate.
"""
import random
import sys
import time
from collections import deque

N = 6
GATE_ROW = 2
TARGET = N - 2          # tram's left cell when it sits at the gate
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWYZ"
DIRS = {"l": (0, -1), "r": (0, 1), "u": (-1, 0), "d": (1, 0)}

RULE = (
    "The tram X must reach the gate at the right end of row 2.\n"
    "  - A flat carriage slides left or right only.\n"
    "  - An upright carriage slides up or down only.\n"
    "  - Carriages never turn and never leave the yard.\n"
    "  - No carriage can pass through another.\n"
    "Move one carriage per turn:  <car> <direction> [cells], e.g. b r 2."
)


def car_cells(car, pos):
    ln, h = car
    r, c = pos
    if h:
        return [(r, c + i) for i in range(ln)]
    return [(r + i, c) for i in range(ln)]


def label_of(i):
    return "X" if i == 0 else LETTERS[i - 1]


def render(cars, pos):
    grid = [["."] * N for _ in range(N)]
    for i, car in enumerate(cars):
        for r, c in car_cells(car, pos[i]):
            grid[r][c] = label_of(i)
    out = ["     " + " ".join(str(c) for c in range(N))]
    out.append("   +" + "--" * N + "+")
    for r in range(N):
        row = f" {r} |" + " ".join(grid[r]) + " |"
        if r == GATE_ROW:
            row += "  <= gate"
        out.append(row)
    out.append("   +" + "--" * N + "+")
    return "\n".join(out)


def random_layout(rng, count=10):
    cars = [(2, True)]
    pos = [(GATE_ROW, 0)]
    grid = [[False] * N for _ in range(N)]
    grid[GATE_ROW][0] = grid[GATE_ROW][1] = True
    tries = 0
    while len(cars) - 1 < count and tries < 500:
        tries += 1
        ln = 3 if rng.random() < 0.25 else 2
        h = rng.random() < 0.5
        r = rng.randrange(N)
        c = rng.randrange(N)
        cells = [(r, c + i) for i in range(ln)] if h else [(r + i, c) for i in range(ln)]
        if any(rr >= N or cc >= N for rr, cc in cells):
            continue
        if any(grid[rr][cc] for rr, cc in cells):
            continue
        for rr, cc in cells:
            grid[rr][cc] = True
        cars.append((ln, h))
        pos.append((r, c))
    return cars, pos


def shortest(cars, start, limit=60000):
    """Breadth-first search for the fewest single-cell slides to the gate."""
    start = tuple(start)
    seen = {start: 0}
    q = deque([start])
    while q:
        state = q.popleft()
        d = seen[state]
        if state[0][1] >= TARGET:
            return d
        occ = 0
        for car, pos in zip(cars, state):
            for r, c in car_cells(car, pos):
                occ |= 1 << (r * N + c)
        for i, car in enumerate(cars):
            ln, h = car
            r, c = state[i]
            if h:
                moves = []
                if c > 0 and not (occ >> (r * N + c - 1)) & 1:
                    moves.append((r, c - 1))
                if c + ln < N and not (occ >> (r * N + c + ln)) & 1:
                    moves.append((r, c + 1))
            else:
                moves = []
                if r > 0 and not (occ >> ((r - 1) * N + c)) & 1:
                    moves.append((r - 1, c))
                if r + ln < N and not (occ >> ((r + ln) * N + c)) & 1:
                    moves.append((r + 1, c))
            for np in moves:
                ns = state[:i] + (np,) + state[i + 1:]
                if ns not in seen:
                    seen[ns] = d + 1
                    q.append(ns)
        if len(seen) > limit:
            return None
    return None


def fallback():
    cars = [(2, True), (2, True), (2, False), (2, False), (2, True)]
    pos = [(GATE_ROW, 0), (0, 0), (0, 5), (4, 3), (4, 0)]
    return cars, pos, shortest(cars, pos)


def new_yard(rng):
    spare = None
    deadline = time.monotonic() + 4.0
    for _ in range(300):
        cars, pos = random_layout(rng)
        d = shortest(cars, pos)
        if d is None:
            continue
        if 8 <= d <= 15:
            return cars, pos, d
        if spare is None and 7 <= d <= 20:
            spare = (cars, pos, d)
        if time.monotonic() > deadline:
            break
    return spare if spare else fallback()


def parse_move(cars, text):
    t = "".join(text.split()).lower()
    if len(t) < 2:
        return None, "Give a car and a direction, like b r 2."
    car = t[0].upper()
    if car == "X":
        idx = 0
    else:
        idx = LETTERS.find(car) + 1
    if idx < 0 or idx >= len(cars):
        return None, f"No carriage {car} in this yard."
    dch = t[1]
    if dch not in DIRS:
        return None, "Direction must be l, r, u or d."
    rest = t[2:]
    if rest and not rest.isdigit():
        return None, "Write the cells as a number, like b r 2."
    count = int(rest) if rest else 1
    if count < 1:
        return None, "Slide at least one cell."
    ln, h = cars[idx]
    if (h and dch in "ud") or (not h and dch in "lr"):
        kind = "slides left and right" if h else "slides up and down"
        return None, f"{car} is {'flat' if h else 'upright'} and {kind}."
    return (idx, dch, count), None


def slide(cars, pos, idx, dch, count):
    ln, h = cars[idx]
    dr, dc = DIRS[dch]
    occupied = set()
    for j, car in enumerate(cars):
        if j != idx:
            occupied.update(car_cells(car, pos[j]))
    r, c = pos[idx]
    for done in range(count):
        r, c = r + dr, c + dc
        cells = [(r, c + k) for k in range(ln)] if h else [(r + k, c) for k in range(ln)]
        if any(not (0 <= rr < N and 0 <= cc < N) for rr, cc in cells):
            return None, f"{label_of(idx)} bumps the depot wall after {done} cell(s)."
        if any(cell in occupied for cell in cells):
            return None, f"{label_of(idx)} is blocked after {done} cell(s)."
    return (r, c), None


def main():
    rng = random.Random()
    cars, pos, par = new_yard(rng)
    pos = list(pos)
    history = []
    moves = 0
    cleared = 0

    print(__doc__.strip().split("\n\n")[0])
    print()
    print(RULE)
    while True:
        print()
        print(render(cars, pos))
        print(f"   moves: {moves}   yards cleared: {cleared}   (par {par})")
        if pos[0][1] >= TARGET:
            print(f"   The night tram rolls through the gate in {moves} moves. Par was {par}.")
            cleared += 1
            try:
                ans = input("   Enter for a new yard, q to quit > ").strip().lower()
            except EOFError:
                print()
                return
            if ans == "q":
                return
            cars, pos, par = new_yard(rng)
            pos = list(pos)
            history = []
            moves = 0
            continue
        try:
            raw = input("   move> ").strip()
        except EOFError:
            print()
            return
        if not raw:
            continue
        cmd = raw.lower()
        if cmd == "q":
            print("   The lamps dim behind you. Good night.")
            return
        if cmd == "?":
            print(RULE)
            continue
        if cmd == "r":
            cars, pos, par = new_yard(rng)
            pos = list(pos)
            history = []
            moves = 0
            print("   A fresh yard rolls in.")
            continue
        if cmd == "u":
            if not history:
                print("   Nothing to undo.")
                continue
            pos, moves, cleared = history.pop()
            pos = list(pos)
            continue
        parsed, err = parse_move(cars, raw)
        if err:
            print("   " + err)
            continue
        idx, dch, count = parsed
        new_pos, err = slide(cars, pos, idx, dch, count)
        if err:
            print("   " + err)
            continue
        history.append((tuple(pos), moves, cleared))
        pos[idx] = new_pos
        moves += count


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n   The lamps dim behind you. Good night.")
        sys.exit(0)
