# Daily Terminal Drop
# Date: 2026-12-22
# Title: Copper Loom: Flip the crossovers so every wire lands on its mark: Switchboard Permutation

#!/usr/bin/env python3
"""Copper Loom: flip the crossovers in the switchboard so every wire lands on its mark."""

import random
import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
SLATE = "\033[38;5;244]"
COPPER = "\033[38;5;173]"
TEAL = "\033[38;5;80]"
GOLD = "\033[38;5;221]"
GREEN = "\033[38;5;107]"
RED = "\033[38;5;203]"

WIRES = ["A", "B", "C", "D", "E", "F", "G", "H"]
STAGES = [
    {"n": 6, "rows": 5, "flips": 2},
    {"n": 7, "rows": 6, "flips": 3},
    {"n": 8, "rows": 7, "flips": 4},
]
USE_COLOR = sys.stdout.isatty()


def c(code, text):
    return f"{code}{text}{RESET}" if USE_COLOR else text


def clear():
    if USE_COLOR:
        sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def make_stage(stage):
    n = stage["n"]
    rows = []
    for _ in range(stage["rows"]):
        a = random.randrange(n - 1)
        rows.append((a, a + 1))
    while True:
        chosen = random.sample(range(stage["rows"]), stage["flips"])
        flips = [i in chosen for i in range(stage["rows"])]
        state = list(range(n))
        for i, (a, b) in enumerate(rows):
            if flips[i]:
                state[a], state[b] = state[b], state[a]
        if state != list(range(n)):
            break
    return {"n": n, "rows": rows, "flips": [False] * stage["rows"],
            "goal": state, "par": stage["flips"]}


def apply_state(base, rows, flips):
    state = list(base)
    for i, (a, b) in enumerate(rows):
        if flips[i]:
            state[a], state[b] = state[b], state[a]
    return state


def labels(seq):
    return " ".join(WIRES[i] for i in seq)


def draw(level, st, moves):
    clear()
    print(c(BOLD, "  COPPER LOOM") + c(SLATE, "   the switchboard puzzle"))
    print(c(SLATE, f"  Stage {level + 1}/{len(STAGES)}   Par {st['par']} flips   Moves {moves}"))
    print()
    print("  " + c(TEAL, "IN  ") + " " + " ".join(WIRES[i] + " " for i in range(st["n"])))
    print()
    for i, (a, b) in enumerate(st["rows"]):
        mark = c(GOLD, " X ") if st["flips"][i] else c(SLATE, " | ")
        tag = c(GOLD, "crossed") if st["flips"][i] else c(SLATE, "straight")
        print(f"  {c(BOLD, str(i + 1))}   [{mark}]   cols {a + 1}-{b + 1}   {tag}")
    print()
    out = apply_state(range(st["n"]), st["rows"], st["flips"])
    cells = []
    for i, v in enumerate(out):
        good = " " if v == st["goal"][i] else "."
        cells.append(WIRES[v] + good)
    print("  " + c(TEAL, "OUT ") + " " + " ".join(cells))
    print("  " + c(GOLD, "GOAL") + "  " + " ".join(WIRES[i] + " " for i in st["goal"]))
    print()
    print(c(DIM, "  Type a row number to flip its crossover. 'q' quits."))


def play_stage(level):
    st = make_stage(STAGES[level])
    moves = 0
    while True:
        draw(level, st, moves)
        out = apply_state(range(st["n"]), st["rows"], st["flips"])
        if out == st["goal"]:
            print()
            par = st["par"]
            if moves <= par:
                print(c(GREEN, f"  Clicked into place in {moves} moves. On par!"))
            else:
                print(c(GREEN, f"  Landed. {moves} moves against a par of {par}."))
            print()
            return moves
        try:
            ans = input("  Flip row > ").strip().lower()
        except EOFError:
            print("\n  Board left open.")
            raise SystemExit(0)
        if ans in ("q", "quit", "exit"):
            print("  Goodbye.")
            raise SystemExit(0)
        if ans.isdigit():
            idx = int(ans) - 1
            if 0 <= idx < len(st["rows"]):
                st["flips"][idx] = not st["flips"][idx]
                moves += 1


def main():
    clear()
    print(c(BOLD, "  COPPER LOOM"))
    print(c(SLATE, "  A bundle of six bright wires dives into an old telephone exchange."))
    print(c(SLATE, "  Each bar of the frame is either a straight run or a crossover."))
    print(c(SLATE, "  Flip the crossovers so every wire exits on the socket marked for it."))
    print()
    print(c(DIM, "  Press Enter to take up the pliers."))
    try:
        input("  > ")
    except EOFError:
        pass
    total = 0
    for level in range(len(STAGES)):
        total += play_stage(level)
        try:
            input("  Press Enter for the next frame.")
        except EOFError:
            pass
    print()
    print(c(GOLD, f"  All {len(STAGES)} frames wired clean. Total moves: {total}."))
    print(c(DIM, "  The night lines hum, and every call gets through."))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Interrupted.")
