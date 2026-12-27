# Daily Terminal Drop
# Date: 2026-12-27
# Title: Slake Cistern: Three Jars, One Measure

#!/usr/bin/env python3
"""SLAKE CISTERN - three jars, one exact measure.

The spring is nearly dry. The cistern must hold exactly the marked
amount before the sun is up. You have three clay jars of different
sizes, and only these moves:

  fa  fill jar A from the spring      ea  empty jar A to the garden
  fb  fill jar B                      eb  empty jar B
  fc  fill jar C                      ec  empty jar C
  ab  pour A into B (and so on: ac, ba, bc, ca, cb)
  u   undo one move      r  reset the level
  n   next level (after a win)        q  quit

A pour stops when the source jar runs dry or the target jar is full.
Every move counts. The par is the shortest path to the mark.
Reach the mark in the cistern jar (the largest one) to win the level.
"""
import random
import sys
from collections import deque

NAMES = ("A", "B", "C")
LEVEL_PARS = (3, 5, 7, 9, 11)
CAP_SETS = ((3, 5, 8), (2, 6, 9), (4, 7, 11), (5, 8, 13), (3, 7, 10), (6, 11, 14))


def shut(msg):
    print(msg)
    sys.exit(0)


def bfs(caps):
    start = (0, 0, 0)
    dist = {start: 0}
    q = deque([start])
    while q:
        st = q.popleft()
        for i in range(3):
            if st[i] != caps[i]:
                ns = list(st)
                ns[i] = caps[i]
                ns = tuple(ns)
                if ns not in dist:
                    dist[ns] = dist[st] + 1
                    q.append(ns)
            if st[i] != 0:
                ns = list(st)
                ns[i] = 0
                ns = tuple(ns)
                if ns not in dist:
                    dist[ns] = dist[st] + 1
                    q.append(ns)
            for j in range(3):
                if i == j or st[i] == 0 or st[j] == caps[j]:
                    continue
                amt = min(st[i], caps[j] - st[j])
                ns = list(st)
                ns[i] -= amt
                ns[j] += amt
                ns = tuple(ns)
                if ns not in dist:
                    dist[ns] = dist[st] + 1
                    q.append(ns)
    return dist


def make_levels(seed):
    rng = random.Random(seed)
    pool = {}
    for caps in CAP_SETS:
        dist = bfs(caps)
        best = {}
        for st, d in dist.items():
            r = st[2]
            if 0 < r < caps[2] and r not in caps[:2] and d > 0:
                if r not in best or d < best[r]:
                    best[r] = d
        for r, d in best.items():
            pool.setdefault(d, []).append((caps, r))
    levels = []
    used = set()
    for idx, par in enumerate(LEVEL_PARS):
        picks = pool.get(par, [])
        reserved = set()
        for later in LEVEL_PARS[idx + 1:]:
            caps_later = {c for c, _ in pool.get(later, [])}
            if len(caps_later) == 1:
                reserved |= caps_later
        fresh = [p for p in picks if p[0] not in used and p[0] not in reserved]
        if not fresh:
            fresh = [p for p in picks if p[0] not in used] or picks
        if fresh:
            pick = rng.choice(fresh)
            used.add(pick[0])
            levels.append((pick, par))
    return rng, levels


def draw(caps, jars, mark):
    print()
    print("  jar     level              cap")
    for i, nm in enumerate(NAMES):
        filled = jars[i]
        bar = "#" * filled + "." * (caps[i] - filled)
        tag = "  <-- mark: {}".format(mark) if i == 2 else ""
        print("   {}   |{}|  {:>2}/{}{}".format(nm, bar, filled, caps[i], tag))
    print()


def legal(cmd, caps, jars):
    if cmd in ("u", "r", "n", "q"):
        return True
    if len(cmd) != 2:
        return False
    a, b = cmd[0], cmd[1]
    if a in "fe":
        if b not in "abc":
            return False
        i = "abc".index(b)
        if a == "f":
            return jars[i] < caps[i]
        return jars[i] > 0
    if a not in "abc" or b not in "abc" or b == a:
        return False
    j = "abc".index(b)
    i = "abc".index(a)
    return jars[i] > 0 and jars[j] < caps[j]


def apply(cmd, caps, jars):
    a, b = cmd[0], cmd[1]
    new = list(jars)
    if a in "fe":
        i = "abc".index(b)
        new[i] = caps[i] if a == "f" else 0
    else:
        i = "abc".index(a)
        j = "abc".index(b)
        amt = min(new[i], caps[j] - new[j])
        new[i] -= amt
        new[j] += amt
    return tuple(new)


def play_level(n, caps, mark, par):
    jars = (0, 0, 0)
    history = []
    moves = 0
    print("=" * 58)
    print("  LEVEL {}   jars {} / {} / {}   cistern mark: {} litres".format(
        n, caps[0], caps[1], caps[2], mark))
    print("  par: {} pours".format(par))
    print("=" * 58)
    while True:
        draw(caps, jars, mark)
        if jars[2] == mark:
            print("  The cistern holds exactly {} litres.".format(mark))
            if moves <= par:
                print("  {} pours - par {} matched or beaten.".format(moves, par))
            else:
                print("  {} pours - par is {}.".format(moves, par))
            return moves
        try:
            cmd = input("move (fa, ab, u, r, q) > ").strip().lower()
        except EOFError:
            leave()
        if not cmd:
            continue
        if cmd == "q":
            shut("You leave the jars by the spring. The mark stays dry.")
        if cmd == "u":
            if history:
                jars = history.pop()
                moves += 1
                print("  Undone. Move count stands at {}.".format(moves))
            else:
                print("  Nothing to undo yet.")
            continue
        if cmd == "r":
            jars = (0, 0, 0)
            history = []
            moves = 0
            print("  All jars emptied. Fresh start.")
            continue
        if cmd == "n":
            print("  Nothing to skip. Solve this level first.")
            continue
        if not legal(cmd, caps, jars):
            print("  '{}' is not a legal move here.".format(cmd))
            print("  Try fa, eb, ab and so on. One jar must hold water;")
            print("  a pour needs a dry gap in the target jar.")
            continue
        history.append(jars)
        jars = apply(cmd, caps, jars)
        moves += 1
        print("  {}  ->  move {}".format(cmd, moves))


def leave():
    print("\nGoodnight. The spring waits for tomorrow.")
    sys.exit(0)


def main():
    print("#" * 58)
    print("  SLAKE CISTERN")
    print("  Three clay jars. One exact mark. The spring is fading.")
    print("#" * 58)
    print("Fill from the spring (fa), empty to the garden (ea),")
    print("or pour one jar into another (ab). Land the mark in the")
    print("cistern jar C. Every move counts; par is the short path.")
    print()
    try:
        seed = "2026-12-27"
        rng, levels = make_levels(seed)
        while not levels:
            rng, levels = make_levels(seed + str(rng.random()))
    except Exception:
        levels = [((3, 5, 8), 4), ((2, 6, 9), 4)]

    total = 0
    for k, ((caps, mark), par) in enumerate(levels, 1):
        total += play_level(k, caps, mark, par)
        print()
        if k < len(levels):
            try:
                ans = input("next level? (n = yes, q = stop) > ").strip().lower()
            except EOFError:
                leave()
            if ans == "q":
                break
            print()
    print("All {} levels done. Total pours: {}.".format(len(levels), total))
    print("The cistern is full. Sleep well.")


if __name__ == "__main__":
    main()
