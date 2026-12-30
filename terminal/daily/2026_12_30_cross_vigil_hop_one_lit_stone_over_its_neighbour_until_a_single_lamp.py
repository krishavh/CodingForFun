# Daily Terminal Drop
# Date: 2026-12-30
# Title: Cross Vigil: Hop one lit stone over its neighbour until a single lamp is left: Lantern Yard: 33 stones, one dark socket, clear the yard to one

#!/usr/bin/env python3
"""CROSS VIGIL - hop one lit stone over its neighbour until a single lamp is left.

Thirty-three threshold stones lie in a cross in the lighthouse yard, each
with a lantern on top. The keeper leaves one socket dark at the start of
the vigil. A lit stone may leap over an adjacent lit stone into the next
empty socket along the same line: the leaping stone lights the empty
socket and the stone it jumped goes dark.

Clear the yard until ONE stone still burns. Nothing else may move.

  move:  f4-d4      leap the stone on f4 over the neighbour to d4
         (an underscore or a space works too:  f4 d4)
  u   undo the last hop          r   reset this yard
  h   ask the keeper for a hint  n   try the next yard
  ?   show the rules again       q   leave the yard

Every yard can be cleared to a single stone. If you run out of hops,
undo or ask for a hint.
"""
import random
import sys

GRID = 7
SYMBOLS = {True: "o", False: "."}


def build_board():
    """Return the set of hole coordinates of the cross-shaped yard."""
    holes = set()
    for r in range(GRID):
        cols = (2, 3, 4) if r in (0, 1, 5, 6) else range(GRID)
        for c in cols:
            holes.add((r, c))
    return holes


HOLES = build_board()
ORDER = sorted(HOLES)
INDEX = {rc: i for i, rc in enumerate(ORDER)}

# A hop is (from_bit, over_bit, into_bit).
HOPS = []
for (r, c) in ORDER:
    for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        mid, dst = (r + dr, c + dc), (r + 2 * dr, c + 2 * dc)
        if mid in HOLES and dst in HOLES:
            HOPS.append((1 << INDEX[(r, c)], 1 << INDEX[mid], 1 << INDEX[dst]))

FULL = (1 << len(ORDER)) - 1

# Yards to play, each given by the socket left dark at the start.
YARDS = (
    ("Keeper's Vigil", (3, 3)),
    ("North Step", (1, 4)),
    ("Inner Gate", (2, 2)),
    ("West Fold", (5, 3)),
    ("South Post", (4, 4)),
)


def name_of(rc):
    r, c = rc
    return "abcdefg"[c] + str(GRID - r)


def rc_of(text):
    if len(text) != 2 or text[0] not in "abcdefg" or text[1] not in "1234567":
        return None
    rc = (GRID - int(text[1]), "abcdefg".index(text[0]))
    return rc if rc in HOLES else None


def hole_at(rc):
    return 1 << INDEX[rc]


def lit(board):
    return [rc for rc in ORDER if board & hole_at(rc)]


def draw(board, yard_name, moves):
    print("\n  " + yard_name + "   hops " + str(moves) + "   lit " + str(len(lit(board))))
    print("      a b c d e f g")
    for r in range(GRID):
        row = "  " + str(GRID - r) + "   "
        for c in range(GRID):
            if (r, c) in HOLES:
                row += SYMBOLS[bool(board & hole_at((r, c)))] + " "
            else:
                row += "  "
        print(row)
    print()


def parse_move(text):
    """Return (from_rc, to_rc) when text holds exactly two socket names."""
    tokens, cur = [], ""
    for ch in text.lower():
        if ch in "abcdefg1234567":
            cur += ch
            if len(cur) == 2:
                tokens.append(cur)
                cur = ""
        elif ch in " \t-_>":
            cur = ""
        else:
            cur = ""
    if cur:
        return None
    if len(tokens) != 2:
        return None
    a, b = rc_of(tokens[0]), rc_of(tokens[1])
    if a is None or b is None:
        return None
    return a, b


def hop_bits(a, b):
    """Return the hop masks for a hop a -> b, or None when it is not a hop."""
    for (x, y, z) in HOPS:
        if x == hole_at(a) and z == hole_at(b):
            return x, y, z
    return None


def find_hint(board):
    """Search for one hop that still leads to a single stone. None if not found."""
    for seed in range(10):
        order = HOPS[:]
        random.Random(seed).shuffle(order)
        dead = set()
        nodes = [0]
        path = []

        def dfs(state):
            if bin(state).count("1") == 1:
                return True
            if state in dead or nodes[0] >= 40000:
                return False
            nodes[0] += 1
            for i, (x, y, z) in enumerate(order):
                if state & x and state & y and not state & z:
                    if dfs(state ^ x ^ y ^ z):
                        path.append(i)
                        return True
            dead.add(state)
            return False

        if dfs(board):
            x, y, z = order[path[-1]]
            start = next(rc for rc in ORDER if x == hole_at(rc))
            end = next(rc for rc in ORDER if z == hole_at(rc))
            return start, end
    return None


def new_yard(i):
    name, dark = YARDS[i % len(YARDS)]
    return name, FULL ^ hole_at(dark), []


def main():
    i = 0
    name, board, history = new_yard(i)
    print(__doc__)

    while True:
        draw(board, name, len(history))

        if bin(board).count("1") == 1:
            only = lit(board)[0]
            print("  One stone still burns: " + name_of(only) + ".")
            print("  The vigil holds in " + str(len(history)) + " hops.")
            print("  n  next yard      u  undo      q  leave the yard\n")

        try:
            raw = input("  hop> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n  The yard goes quiet.")
            return

        if not raw:
            continue
        if raw in ("q", "quit", "exit"):
            print("  The keeper nods and closes the gate.")
            return
        if raw in ("?", "help", "rules"):
            print(__doc__)
            continue
        if raw == "u":
            if history:
                board = history.pop()
                print("  Undone.")
            else:
                print("  Nothing to undo.")
            continue
        if raw == "r":
            name, board, history = new_yard(i)
            print("  The yard is laid out fresh.")
            continue
        if raw == "n":
            i += 1
            name, board, history = new_yard(i)
            print("  A new yard: " + name + ".")
            continue
        if raw == "h":
            if bin(board).count("1") == 1:
                print("  The yard is already cleared.")
                continue
            print("  The keeper thinks...")
            hint = find_hint(board)
            if hint is None:
                print("  No path seen from here. Try u to undo, or r to reset.")
            else:
                print("  Try " + name_of(hint[0]) + "-" + name_of(hint[1]) + ".")
            continue

        move = parse_move(raw)
        if move is None:
            print("  I need two sockets, like f4-d4. Type ? for the rules.")
            continue
        bits = hop_bits(move[0], move[1])
        if bits is None:
            print("  " + name_of(move[0]) + " and " + name_of(move[1]) + " are not in a line two apart.")
            continue
        x, y, z = bits
        if not (board & x):
            print("  " + name_of(move[0]) + " has no stone on it.")
            continue
        if not (board & y):
            print("  " + name_of(move[1]) + " is not the neighbour in between.")
            continue
        if board & z:
            print("  " + name_of(move[1]) + " is not empty.")
            continue
        mid = next(rc for rc in ORDER if y == hole_at(rc))
        history.append(board)
        board = board ^ x ^ y ^ z
        print("  " + name_of(move[0]) + " leaps over " + name_of(mid) + " into " + name_of(move[1]) + ".")


if __name__ == "__main__":
    main()
