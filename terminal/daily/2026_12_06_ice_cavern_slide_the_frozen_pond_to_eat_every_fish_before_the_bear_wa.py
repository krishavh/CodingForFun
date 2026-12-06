# Daily Terminal Drop
# Date: 2026-12-06
# Title: Ice Cavern: Slide the frozen pond to eat every fish before the bear wakes

# Daily Terminal Drop
# Date: 2026-12-06
# Title: Ice Cavern
# Subtitle: Slide the frozen pond to eat every fish before the bear wakes

import random

W, H = 9, 7
BEAR_MOVES = 40  # turns before the bear wakes


def new_game():
    while True:
        cells = {}
        spots = [(x, y) for x in range(W) for y in range(H)]
        penguin = random.choice(spots)
        spots.remove(penguin)
        bear = random.choice(spots)
        spots.remove(bear)
        if abs(penguin[0] - bear[0]) + abs(penguin[1] - bear[1]) < 4:
            continue
        fish = set()
        while len(fish) < 6:
            f = random.choice(spots)
            fish.add(f)
        # every fish reachable? flood fill from penguin using slide moves
        if reachable(penguin, fish, bear, spots):
            return {
                "penguin": penguin,
                "bear": bear,
                "fish": fish,
                "turns": BEAR_MOVES,
                "msg": "Slide! Eat all 6 fish.",
            }


def slide(pos, dx, dy, spots):
    """Slide until hitting an edge."""
    x, y = pos
    while True:
        nx, ny = x + dx, y + dy
        if (nx, ny) not in spots:
            return (x, y)
        x, y = nx, ny


def reachable(start, fish, bear, spots):
    seen = {start}
    stack = [start]
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    while stack:
        pos = stack.pop()
        for dx, dy in dirs:
            end = slide(pos, dx, dy, spots)
            if end not in seen:
                seen.add(end)
                stack.append(end)
    return all(f in seen for f in fish)


def draw(g):
    print()
    turns = g["turns"]
    print("  ICE CAVERN   turns left: %d   fish left: %d" % (turns, len(g["fish"])))
    print("  P=penguin  B=bear  *=fish  .=ice")
    print("  +" + "-" * (W * 2 + 1) + "+")
    for y in range(H):
        row = []
        for x in range(W):
            c = "."
            if (x, y) in g["fish"]:
                c = "*"
            if (x, y) == g["bear"]:
                c = "B"
            if (x, y) == g["penguin"]:
                c = "P"
            row.append(c)
        print("  | " + " ".join(row) + " |")
    print("  +" + "-" * (W * 2 + 1) + "+")
    print("  " + g["msg"])


def main():
    g = new_game()
    dirs = {"a": (-1, 0), "d": (1, 0), "w": (0, -1), "s": (0, 1)}
    spots = [(x, y) for x in range(W) for y in range(H)]
    print("ICE CAVERN: slide on the ice (wasd). Eat all fish")
    print("before the bear wakes in %d turns!" % BEAR_MOVES)
    while True:
        draw(g)
        if not g["fish"]:
            print("YOU WIN! All fish eaten with %d turns left." % g["turns"])
            return
        if g["turns"] <= 0:
            print("THE BEAR WOKE UP! Bear eats penguin. Game over.")
            return
        try:
            move = input("move (wasd), q=quit: ").strip().lower()
        except EOFError:
            print("Bye!")
            return
        if move == "q":
            print("Bye!")
            return
        if move not in dirs:
            g["msg"] = "Use w/a/s/d to slide, q to quit."
            continue
        dx, dy = dirs[move]
        end = slide(g["penguin"], dx, dy, spots)
        if end == g["penguin"]:
            g["msg"] = "Blocked! No slide that way."
            continue
        g["penguin"] = end
        g["turns"] -= 1
        if end in g["fish"]:
            g["fish"].discard(end)
            g["msg"] = "SLURP! Fish eaten. %d left." % len(g["fish"])
        else:
            g["msg"] = "Slide!"
        if end == g["bear"] or g["penguin"] == g["bear"]:
            print("You slid into the BEAR! Bear eats penguin. Game over.")
            return


if __name__ == "__main__":
    main()
