# Daily Terminal Drop
# Date: 2026-12-28
# Title: Cairn Toll: Lift stones from the piles, but never the last one: Misere Stone Count

#!/usr/bin/env python3
"""CAIRN TOLL - a misere stone game against the bridge keeper.

Stones sit in cairns by a toll bridge. Each turn you lift stones from
ONE cairn, any number, from one stone up to the whole pile. The player
who lifts the very last stone of all must carry it over the bridge and
pays the toll. So leave stones in a shape the keeper cannot escape.

  turn format:  <cairn> <stones>     e.g.  2 3   lifts 3 stones from cairn 2
  r   reset the cairns of this level      q   walk away
  ?   show the rule again

Win five crossings in a row. The keeper gets sharper each time.
"""
import random
import sys

# Each level is a list of cairn heights. The keeper's slip is the chance
# that the keeper picks a losing move even when a winning one exists.
LEVELS = (
    ((2, 3), 0.40),
    ((1, 4, 6), 0.25),
    ((3, 5, 7), 0.15),
    ((2, 4, 6, 8), 0.05),
    ((1, 3, 5, 7, 9), 0.0),
)

RULE = ("Stones sit in cairns by a toll bridge. Each turn you lift stones "
        "from ONE cairn, any number. The player who lifts the very last "
        "stone of all pays the toll. So leave stones in the shape the "
        "keeper cannot escape.")


def say(msg):
    print("  " + msg)


def show(heaps, number):
    print()
    print("  crossing {} of {}".format(number + 1, len(LEVELS)))
    for i, h in enumerate(heaps):
        bar = "o " * h
        tag = "{:>2}  |{}|".format(h, bar.rstrip())
        say("cairn {} :  {}".format(i + 1, tag))
    print()


def all_moves(heaps):
    for i, h in enumerate(heaps):
        for k in range(1, h + 1):
            rest = list(heaps)
            rest[i] -= k
            yield i, k, tuple(rest)


def losing(start):
    """True if the player to move from this position is losing (misere nim)."""
    heaps = [h for h in start if h > 0]
    if all(h == 1 for h in heaps):
        return len(heaps) % 2 == 1
    xor = 0
    for h in heaps:
        xor ^= h
    return xor == 0


def keeper_move(heaps, slip):
    safe = [(i, k, rest) for i, k, rest in all_moves(heaps)
            if any(h > 0 for h in rest)]
    if not safe:
        i, k, rest = next(all_moves(heaps))
        return i, k, rest
    good = [m for m in safe if losing(m[2])]
    if good and random.random() >= slip:
        return random.choice(good)
    return random.choice(safe)


def ask_heaps(heaps):
    while True:
        line = input("  your lift (cairn stones) > ").strip().lower()
        if line in ("q", "quit"):
            print("\n  You leave the stones where they lie. The toll goes unpaid.")
            sys.exit(0)
        if line in ("?", "help"):
            print("\n  " + RULE)
            print("  Example:  2 3   lifts 3 stones from cairn 2.\n")
            continue
        if line in ("r", "reset"):
            return None
        parts = line.split()
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            say("Give a cairn and a count, like  2 3 .")
            continue
        c, k = int(parts[0]), int(parts[1])
        if not (1 <= c <= len(heaps)):
            say("There are cairns 1 to {}.".format(len(heaps)))
            continue
        if k < 1 or k > heaps[c - 1]:
            say("Cairn {} holds {} {}.".format(c, heaps[c - 1], "stone" if heaps[c - 1] == 1 else "stones"))
            continue
        rest = list(heaps)
        rest[c - 1] -= k
        return tuple(rest), c - 1, k


def play_level(number, layout, slip):
    heaps = tuple(layout)
    show(heaps, number)
    while True:
        answer = ask_heaps(heaps)
        if answer is None:
            heaps = tuple(layout)
            show(heaps, number)
            continue
        heaps, c, k = answer
        say("You lift {} from cairn {}.".format(k, c + 1))
        if not any(heaps):
            show(heaps, number)
            say("That was the last stone of all. The toll is yours to pay.")
            say("The keeper laughs, low and dry.")
            say("Try again: press r to reset this crossing.")
            if not input("  again (r) or walk on (q) > ").strip().lower().startswith("q"):
                heaps = tuple(layout)
                show(heaps, number)
                continue
            sys.exit(0)
        show(heaps, number)
        c, k, heaps = keeper_move(heaps, slip)
        say("The keeper lifts {} from cairn {}.".format(k, c + 1))
        show(heaps, number)
        if not any(heaps):
            say("The keeper lifts the last stone and pays your toll.")
            say("Crossing {} is yours.".format(number + 1))
            return True


def main():
    random.seed()
    print("=" * 60)
    print("  CAIRN TOLL")
    print("  " + RULE)
    print("  Lift stones from one cairn. Never lift the last stone.")
    print("=" * 60)
    wins = 0
    for number, (layout, slip) in enumerate(LEVELS):
        play_level(number, layout, slip)
        wins += 1
        if number < len(LEVELS) - 1:
            print()
            print("  Next crossing: the keeper watches closer.")
    print()
    print("=" * 60)
    print("  Five crossings, five tolls paid by the keeper.")
    print("  The bridge is yours to walk, and no stone left owing.")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n  The bridge waits. Farewell.")
