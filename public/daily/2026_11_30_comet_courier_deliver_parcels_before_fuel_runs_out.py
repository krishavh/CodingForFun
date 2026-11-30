# Daily Terminal Drop
# Date: 2026-11-30
# Title: Comet Courier: Deliver parcels before fuel runs out

#!/usr/bin/env python3
"""COMET COURIER - deliver parcels before fuel runs out!

Each turn you spend fuel to move.
Green parcels: pick up (cost 1 move each).
Houses: deliver matching colors (score!).
Blue stars: refuel +3.
Asteroids: block, going costs 2.
Fuel 0 = game over. Deliver 8 to win!
Grid wraps: fly off right, appear left!
"""
import os
import random

W, H = 10, 7
WIN_SCORE = 8

COLS = ["G", "P", "O"]  # parcel colors: Green, Pink, Orange


def clear():
    os.system("clear" if os.name == "posix" else "cls")


class Thing:
    def __init__(self, kind, color=None):
        self.kind = kind  # parcel, house, star, rock
        self.color = color


def far(x, y, pts):
    for _ in range(60):
        nx, ny = random.randrange(W), random.randrange(H)
        if (nx, ny) not in pts and (nx, ny) != (0, 0):
            return (nx, ny)
    return None


def setup():
    random.seed(None)
    pts = {(0, 0)}
    things = {}
    spots = []
    for _ in range(4):  # parcels
        spots.append(("parcel", random.choice(COLS)))
    for c in COLS:  # one house per color
        spots.append(("house", c))
    for _ in range(3):
        spots.append(("star", None))
    for _ in range(6):
        spots.append(("rock", None))
    for kind, c in spots:
        p = far(0, 0, pts)
        if p:
            pts.add(p)
            things[p] = Thing(kind, c)
    return things


def draw(things, bag, fuel, score, msg):
    clear()
    print("COMET COURIER  |  delivered %d/%d  fuel %d  bag %d/3" %
          (score, WIN_SCORE, fuel, len(bag)))
    print()
    top = "  +" + "---" * W + "+"
    print(top)
    for y in range(H):
        row = "  |"
        for x in range(W):
            t = things.get((x, y))
            if (x, y) == (0, 0):
                row += " \\ "
            elif t is None:
                row += " . "
            elif t.kind == "parcel":
                row += " %s " % t.color.lower()
            elif t.kind == "house":
                row += " %s " % t.color
            elif t.kind == "star":
                row += " * "
            else:
                row += " # "
        row += "|"
        print(row)
    print(top)
    print("You: \\   parcels: g/p/o   houses: G/P/O   stars: *   rocks: #")
    print("Moves: w a s d  (q quit)   grid wraps around edges")
    print()
    if msg:
        print(msg)
    print()


def cost(things, x, y):
    """Fuel cost to enter (x, y), wrap included. None if blocked? never."""
    p = (x % W, y % H)
    t = things.get(p)
    if t and t.kind == "rock":
        return 2
    return 1


def main():
    things = setup()
    px, py = 0, 0
    fuel = 20
    score = 0
    bag = []
    msg = "Deliver 8 parcels. Watch your fuel!"
    while True:
        # respawn pieces to keep the game going
        if score + len(bag) + sum(1 for t in things.values() if t.kind == "parcel") < WIN_SCORE + 3:
            p = far(0, 0, set(things) | {(px, py)})
            if p:
                things[p] = Thing("parcel", random.choice(COLS))
        draw(things, bag, fuel, score, msg)
        if score >= WIN_SCORE:
            print("YOU WIN! All parcels delivered with %d fuel spare." % fuel)
            return
        if fuel <= 0:
            print("OUT OF FUEL. Delivered %d parcels. Bye!" % score)
            return
        cmd = input("move> ").strip().lower()
        if cmd == "q":
            print("Bye! Delivered %d." % score)
            return
        if cmd not in ("w", "a", "s", "d"):
            msg = "? Use w a s d or q."
            continue
        dx, dy = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}[cmd]
        nx, ny = (px + dx) % W, (py + dy) % H
        c = cost(things, nx, ny)
        if c > fuel:
            msg = "Not enough fuel for that rock hop!"
            continue
        fuel -= c
        px, py = nx, ny
        msg = ""
        t = things.get((px, py))
        if t:
            if t.kind == "parcel":
                if len(bag) >= 3:
                    msg = "Bag full! Deliver first."
                    fuel += c  # no move, refund? keep simple: stood still
                    px, py = (px - dx) % W, (py - dy) % H
                else:
                    bag.append(t.color)
                    del things[(px, py)]
                    msg = "Picked %s parcel." % t.color
            elif t.kind == "house":
                if t.color in bag:
                    bag.remove(t.color)
                    score += 1
                    msg = "Delivered! %d/%d" % (score, WIN_SCORE)
                    del things[(px, py)]
                else:
                    msg = "No %s parcel in bag." % t.color
            elif t.kind == "star":
                fuel += 3
                del things[(px, py)]
                msg = "+3 fuel!"
            else:
                msg = "Ouch! Rock cost 2."
        if fuel <= 0 and score < WIN_SCORE:
            msg = msg + " Fuel empty!"


if __name__ == "__main__":
    main()
