# Daily Terminal Drop
# Date: 2026-12-05
# Title: Mole Mine: Dig the tunnel to the golden nugget before the dirt runs out

# Daily Terminal Drop
# Date: 2026-12-05
# Title: Mole Mine
# Subtitle: Dig the tunnel to the golden nugget before the dirt runs out

import random

W = 8
DEPTH = 10
DIRTY = 22  # shovels of dirt you can move

class Game:
    pass

def new_mole():
    g = Game()
    g.x = random.randrange(W)
    g.y = 0
    g.dirt = DIRTY
    while True:
        g.gold = (random.randrange(W), random.randrange(2, DEPTH))
        if (g.gold[0], g.gold[1]) != (g.x, 0):
            break
    g.rocks = set()
    while len(g.rocks) < 6:
        p = (random.randrange(W), random.randrange(DEPTH))
        if p != (g.x, 0) and p != g.gold:
            g.rocks.add(p)
    g.dug = set()
    g.alive = True
    g.msg = "Dig down to the GOLDEN NUGGET!"
    return g

def draw(g):
    grid = []
    for y in range(DEPTH):
        row = []
        for x in range(W):
            if (x, y) == (g.x, g.y):
                row.append("M")
            elif (x, y) == g.gold:
                row.append("$" if (x, y) in g.dug else "?")
            elif (x, y) in g.rocks and (x, y) not in g.dug:
                row.append("O")
            elif (x, y) in g.dug:
                row.append(".")
            else:
                row.append("#")
        grid.append(row)
    print()
    print("  MOLE MINE   dirt left: %d" % g.dirt)
    print("  M=mole  #=dirt  O=rock  .=tunnel  $=GOLD")
    print("  +" + "-" * (W * 2 + 1) + "+")
    for row in grid:
        print("  | " + " ".join(row) + " |")
    print("  +" + "-" * (W * 2 + 1) + "+")
    if g.msg:
        print("  " + g.msg)
    print("  Moves: a/d/w/s (or arrows), q=quit. Rocks cost 3 dirt!")

def step(g, dx, dy):
    nx, ny = g.x + dx, g.y + dy
    if not (0 <= nx < W and 0 <= ny < DEPTH):
        g.msg = "Clay wall. Try another way."
        return
    if g.dirt <= 0:
        g.msg = "Out of dirt!"
        return
    cost = 1
    g.x, g.y = nx, ny
    if (nx, ny) not in g.dug:
        if (nx, ny) in g.rocks:
            cost = 3
        g.dirt -= cost
        g.dug.add((nx, ny))
        g.msg = {1: "Dig!", 3: "Crunch! A rock! (-3)"}[cost]
    else:
        g.msg = ""
    if (nx, ny) == g.gold:
        g.msg = "GOLDEN NUGGET! You win!"
        g.alive = False
    elif g.dirt <= 0:
        g.msg = "Out of dirt! The mine collapsed."
        g.alive = False

def main():
    g = new_mole()
    keys = {
        "a": (-1, 0), "d": (1, 0), "w": (0, -1), "s": (0, 1),
        "\x1b[D": (-1, 0), "\x1b[C": (1, 0), "\x1b[A": (0, -1), "\x1b[B": (0, 1),
    }
    while g.alive:
        draw(g)
        ch = input("  > ").strip().lower()
        if ch == "q":
            print("  Bye. The nugget waits.")
            return
        if ch in keys:
            step(g, *keys[ch])
        elif ch:
            g.msg = "? Use a/d/w/s."
    draw(g)
    if (g.x, g.y) == g.gold:
        print("  You reached the golden nugget with %d dirt to spare!" % g.dirt)
    else:
        print("  The nugget stays buried at depth %d." % (g.gold[1] + 1))
    print()

if __name__ == "__main__":
    main()
