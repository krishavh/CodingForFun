# Daily Terminal Drop
# Date: 2026-12-31
# Title: Quay Tally: Weigh twelve sealed crates three times to find the heavy one: Customs Dock: a hidden ingot, two pans, no peeking

#!/usr/bin/env python3
"""QUAY TALLY - weigh twelve sealed crates three times to find the heavy one.

A customs dock at the far end of the harbour holds twelve numbered crates.
One of them carries a smuggled ingot and is a hair heavier than the rest.
The other eleven weigh exactly the same. The weighmaster has an old
two-pan balance and no weights.

You have THREE weighings. Each weighing must put the SAME number of crates
on each pan (one to six), and no crate may sit on both pans.

  weighing:  1 2 3 4 | 5 6 7 8     (or  1 2 3 4 vs 5 6 7 8)
  g 7   guess that crate 7 carries the ingot
  h     ask the weighmaster for a hint
  r     bring a fresh set of crates
  ?     show these rules again
  q     leave the dock

A crate marked ? still stands; a crate marked . is known fine.
"""
import random
import re

TOTAL = 12
TRIES = 3
ALL = list(range(1, TOTAL + 1))


def draw(solved, used, cands):
    print()
    print("  solved: %d      weighings left: %d" % (solved, TRIES - used))
    print("  crate   " + "".join("%3d" % i for i in ALL))
    print("  status  " + "".join("%3s" % ("?" if i in cands else ".") for i in ALL))
    if len(cands) == 1:
        print("  Only crate %d still stands." % cands[0])
    print()


def parse_weigh(raw):
    """Return (left, right) as lists of crate numbers, or an error string."""
    parts = re.split(r"\||\bvs\b|\bversus\b", raw)
    if len(parts) != 2:
        return "Use two pans:  1 2 3 4 | 5 6 7 8"
    left = [int(x) for x in re.findall(r"\d+", parts[0])]
    right = [int(x) for x in re.findall(r"\d+", parts[1])]
    if not left or not right:
        return "Both pans need at least one crate."
    if len(left) != len(right):
        return "Both pans must hold the same number of crates."
    if len(left) > TOTAL // 2:
        return "A pan holds at most six crates."
    if len(set(left + right)) != len(left) + len(right):
        return "A crate cannot sit on both pans."
    if any(n < 1 or n > TOTAL for n in left + right):
        return "Crates are numbered 1 to 12."
    return left, right


def weigh(left, right, hidden, cands):
    """Run one weighing. Return (new_cands, result_text)."""
    lw = len(left) + (1 if hidden in left else 0)
    rw = len(right) + (1 if hidden in right else 0)
    if lw > rw:
        return [c for c in cands if c in left], "the left pan drops"
    if rw > lw:
        return [c for c in cands if c in right], "the right pan drops"
    spill = set(left) | set(right)
    return [c for c in cands if c not in spill], "the pans stay level"


def hint(cands):
    if len(cands) == 1:
        return "Crate %d is the only one left. Guess it:  g %d" % (cands[0], cands[0])
    cleared = [c for c in ALL if c not in cands]
    if len(cands) == 2 and cleared:
        a = cands[0]
        return "Set crate %d against the cleared crate %d:  %d | %d" % (a, cleared[0], a, cleared[0])
    k = -(-len(cands) // 3)
    left = cands[:k]
    rest = cands[k:]
    right = rest[:k]
    if len(right) < k:
        right = right + cleared[: k - len(right)]
    leftover = rest[k:]
    line = "Weigh %s | %s." % (" ".join(map(str, left)), " ".join(map(str, right)))
    line += " If one pan drops, the heavy crate is on it."
    if leftover:
        line += " If the pans stay level, it is %s." % (
            "crate %d" % leftover[0] if len(leftover) == 1
            else "one of " + ", ".join(map(str, leftover))
        )
    else:
        line += " The pans cannot stay level."
    return line


def fresh():
    return random.choice(ALL), ALL[:]


def main():
    print(__doc__)
    hidden, cands = fresh()
    used = 0
    solved = 0
    print("\n  Twelve crates, one ingot. The dock is quiet.\n")

    while True:
        draw(solved, used, cands)
        try:
            raw = input("  weigh> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n  The dock goes quiet.")
            return
        if not raw:
            continue
        if raw in ("q", "quit", "exit"):
            print("  The weighmaster lifts the lantern and walks away.")
            return
        if raw in ("?", "help", "rules"):
            print(__doc__)
            continue
        if raw in ("h", "hint"):
            print("  " + hint(cands))
            continue
        if raw in ("r", "reset"):
            if len(cands) > 1 or used > 0:
                hidden, cands = fresh()
                used = 0
                print("  Fresh crates set down on the dock.")
            else:
                print("  These crates are fresh already.")
            continue

        guess = re.match(r"^g(?:uess)?\s*(\d+)$", raw)
        if guess:
            n = int(guess.group(1))
            if n < 1 or n > TOTAL:
                print("  Crates are numbered 1 to 12.")
            elif n == hidden:
                solved += 1
                print("  Crate %d is the one! The ingot clinks inside. (%d weighing%s.)"
                      % (n, used, "" if used == 1 else "s"))
                print("  A new set of crates is set down.")
                hidden, cands = fresh()
                used = 0
            elif n in cands:
                cands.remove(n)
                print("  Crate %d comes up normal. It is cleared." % n)
            else:
                print("  Crate %d is already cleared." % n)
            continue

        if re.match(r"^\d", raw):
            if used >= TRIES:
                print("  No weighings left. Name the crate:  g 5")
                continue
            parsed = parse_weigh(raw)
            if isinstance(parsed, str):
                print("  " + parsed)
                continue
            left, right = parsed
            cands, result = weigh(left, right, hidden, cands)
            used += 1
            print("  You lift the crates and set them down. %s." % result.capitalize())
            continue

        print("  Unknown command. ? shows the rules.")


if __name__ == "__main__":
    main()
