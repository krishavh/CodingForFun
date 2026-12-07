# Daily Terminal Drop
# Date: 2026-12-07
# Title: Aqueduct Garden: Spin the aqueduct tiles to water every flower bed

# Daily Terminal Drop
# Date: 2026-12-07
# Title: Aqueduct Garden: Spin the aqueduct tiles to water every flower bed
#
# Rotate pipe tiles on a grid so river water flowing in from the spring
# (S) reaches every flower (*) before your spins run out. Wet tiles turn
# into heavy pipes. The spring and the flower beds are fixed; you spin
# the plain tiles between them.

import random

W, H = 6, 5
N_FLOWS = 4
LIMIT = 60  # spins allowed

# mask bits: N=1, E=2, S=4, W=8
LIGHT = {1: "\u2502", 2: "\u2500", 3: "\u2514", 4: "\u2502", 5: "\u2502",
         6: "\u250c", 7: "\u251c", 8: "\u2500", 9: "\u2518", 10: "\u2500",
         11: "\u2534", 12: "\u2510", 13: "\u2524", 14: "\u252c", 15: "\u253c"}
HEAVY = {1: "\u2503", 2: "\u2501", 3: "\u2515", 4: "\u2503", 5: "\u2503",
         6: "\u250f", 7: "\u2523", 8: "\u2501", 9: "\u251b", 10: "\u2501",
         11: "\u253b", 12: "\u2513", 13: "\u252b", 14: "\u2533", 15: "\u254b"}
# (dx, dy, bit) for N, E, S, W
DIRS = [(0, -1, 1), (1, 0, 2), (0, 1, 4), (-1, 0, 8)]
OPP = {1: 4, 2: 8, 4: 1, 8: 2}


def rot(m):
    """Spin a tile mask one step clockwise: N->E, E->S, S->W, W->N."""
    return ((m << 1) | (m >> 3)) & 15


def spanning_tree(src):
    """Randomized DFS over the whole grid. Returns {cell: mask}."""
    masks = {(x, y): 0 for x in range(W) for y in range(H)}
    stack = [src]
    seen = {src}
    while stack:
        c = stack.pop()
        x, y = c
        nbrs = []
        for dx, dy, bit in DIRS:
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen:
                nbrs.append((n, bit))
        random.shuffle(nbrs)
        for n, bit in nbrs:
            if n not in seen:
                seen.add(n)
                masks[c] |= bit
                masks[n] |= OPP[bit]
                stack.append(n)
    return masks


def watered(masks, src):
    """BFS from the spring through matching openings."""
    wet = {src}
    stack = [src]
    while stack:
        x, y = stack.pop()
        for dx, dy, bit in DIRS:
            if not (masks[(x, y)] & bit):
                continue
            n = (x + dx, y + dy)
            if n in masks and n not in wet and (masks[n] & OPP[bit]):
                wet.add(n)
                stack.append(n)
    return wet


def new_game():
    while True:
        src = (0, random.randrange(H))
        masks = spanning_tree(src)
        spots = [c for c in masks if c != src]
        flowers = set(random.sample(spots, N_FLOWS))
        fixed = flowers | {src}
        # scramble every tile except the spring and the flower beds
        for c in masks:
            if c in fixed:
                continue
            for _ in range(random.randrange(4)):
                masks[c] = rot(masks[c])
        if flowers <= watered(masks, src):
            continue  # already solved by luck; reshuffle
        return masks, src, flowers


def draw(masks, src, flowers, wet, cx, cy, left):
    print()
    print("  AQUEDUCT GARDEN   spins left: %d   flowers watered: %d/%d"
          % (left, len(wet & flowers), len(flowers)))
    print("  S tile = spring (fixed, always wet)   * = dry flower bed")
    print("  O = watered flower.  The glyph shows each tile's openings.")
    print("  Heavy pipe = wet, light pipe = dry.")
    for y in range(H):
        row = []
        for x in range(W):
            c = (x, y)
            if c == src:
                row.append(HEAVY[masks[c]] + "S")
            elif c in flowers:
                row.append((HEAVY if c in wet else LIGHT)[masks[c]]
                           + ("O" if c in wet else "*"))
            else:
                row.append((HEAVY if c in wet else LIGHT)[masks[c]] + " ")
        print("  | " + "".join(row) + "|")
        mark = "".join(("^ " if x == cx else "  ") for x in range(W))
        print("  | " + (mark if y == cy else "  " * W) + "|")
    print("  Move cursor: w/a/s/d.  Spin tile under cursor: r.  q = quit.")


def main():
    masks, src, flowers = new_game()
    wet = watered(masks, src)
    cx, cy = src
    left = LIMIT
    print("AQUEDUCT GARDEN: the spring flows in at S on the left wall.")
    print("Spin the aqueduct tiles (r) so water reaches all %d flowers (*)"
          % len(flowers))
    print("before you run out of spins (%d). Wet pipes turn heavy." % LIMIT)
    while True:
        draw(masks, src, flowers, wet, cx, cy, left)
        if flowers <= wet:
            print("YOU WIN! Every flower bed drinks. %d spins to spare." % left)
            return
        if left <= 0:
            print("OUT OF SPINS! The garden dries up. Game over.")
            return
        try:
            key = input("spin/move: ").strip().lower()
        except EOFError:
            print("Bye!")
            return
        if key == "q":
            print("Bye!")
            return
        if key == "r":
            masks[(cx, cy)] = rot(masks[(cx, cy)])
            left -= 1
            wet = watered(masks, src)
            continue
        move = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}.get(key)
        if move is None:
            print("Use w/a/s/d to move, r to spin, q to quit.")
            continue
        cx = min(max(cx + move[0], 0), W - 1)
        cy = min(max(cy + move[1], 0), H - 1)


if __name__ == "__main__":
    main()