# Daily Terminal Drop
# Date: 2026-12-03
# Title: Bee Line: Pollen run before the birds get you

# Daily Terminal Drop
# Date: 2026-12-03
# Title: Bee Line
# Subtitle: Pollen run before the birds get you

import os
import sys
import random
import time

W, H = 21, 13
CLEAR = "clear" if os.name == "posix" else "cls"
FLOWERS = 8
TARGET = 60


class Bee:
    def __init__(self):
        self.x = W // 2
        self.y = H // 2


def new_flowers(bee, birds):
    out = []
    while len(out) < FLOWERS:
        x, y = random.randrange(W), random.randrange(H)
        if (x, y) == (bee.x, bee.y):
            continue
        if any(b["x"] == x and b["y"] == y for b in birds):
            continue
        if any(f[0] == x and f[1] == y for f in out):
            continue
        out.append((x, y))
    return out


def new_bird():
    side = random.choice(["t", "b", "l", "r"])
    if side == "t":
        return {"x": random.randrange(W), "y": 0, "dx": random.choice([-1, 0, 1]), "dy": 1}
    if side == "b":
        return {"x": random.randrange(W), "y": H - 1, "dx": random.choice([-1, 0, 1]), "dy": -1}
    if side == "l":
        return {"x": 0, "y": random.randrange(H), "dx": 1, "dy": random.choice([-1, 0, 1])}
    return {"x": W - 1, "y": random.randrange(H), "dx": -1, "dy": random.choice([-1, 0, 1])}


def draw(bee, flowers, birds, pollen, msg):
    os.system(CLEAR)
    print("BEE LINE  |  pollen %d/%d" % (pollen, TARGET))
    print("Arrows/wasd move. Grab pollen, dodge the birds (v). Q quits.")
    print()
    print("+" + "-" * W + "+")
    for y in range(H):
        line = "|"
        for x in range(W):
            if x == bee.x and y == bee.y:
                line += "B"
            elif any(b["x"] == x and b["y"] == y for b in birds):
                line += "v"
            elif (x, y) in flowers:
                line += "*"
            else:
                line += " "
        line += "|"
        print(line)
    print("+" + "-" * W + "+")
    print(msg)


def read_key(timeout):
    import termios
    import tty
    import select
    fd = sys.stdin.fileno()
    if not sys.stdin.isatty():
        return "q"
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        r, _, _ = select.select([sys.stdin], [], [], timeout)
        if r:
            return sys.stdin.read(1)
        return None
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def main():
    bee = Bee()
    birds = []
    pollen = 0
    msg = "Go!"
    flowers = new_flowers(bee, birds)
    bird_tick = 0
    while True:
        draw(bee, flowers, birds, pollen, msg)
        if pollen >= TARGET:
            print("You filled the hive with %d pollen!" % pollen)
            return
        key = read_key(0.15)
        if key is None:
            key = ""
        if key in ("q", "Q", "\x03"):
            print("Pollinating ended. Pollen: %d" % pollen)
            return
        dx, dy = 0, 0
        if key in ("a", "A", "\x1b[D", "4"):
            dx = -1
        elif key in ("d", "D", "\x1b[C", "6"):
            dx = 1
        elif key in ("w", "W", "\x1b[A", "8"):
            dy = -1
        elif key in ("s", "S", "\x1b[B", "2"):
            dy = 1
        if key == "\x1b":
            pass
        bee.x = max(0, min(W - 1, bee.x + dx))
        bee.y = max(0, min(H - 1, bee.y + dy))
        if (bee.x, bee.y) in flowers:
            flowers.remove((bee.x, bee.y))
            pollen += 1
            birds.append(new_bird())
            if len(flowers) < FLOWERS:
                flowers = new_flowers(bee, birds)
        bird_tick += 1
        if bird_tick % 2 == 0:
            for b in birds:
                b["x"] += b["dx"]
                b["y"] += b["dy"]
            birds = [b for b in birds if 0 <= b["x"] < W and 0 <= b["y"] < H]
            if random.random() < 0.25 and len(birds) < 14:
                birds.append(new_bird())
        if any(b["x"] == bee.x and b["y"] == bee.y for b in birds):
            draw(bee, flowers, birds, pollen, "Stung!")
            print("A bird got you! Pollen: %d" % pollen)
            return
        msg = "Pollen %d/%d" % (pollen, TARGET)


if __name__ == "__main__":
    main()
