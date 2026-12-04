# Daily Terminal Drop
# Date: 2026-12-04
# Title: Fog Harbor: Send the light beam home before the fog swallows it

# Daily Terminal Drop
# Date: 2026-12-04
# Title: Fog Harbor
# Subtitle: Send the light beam home before the fog swallows it

import os
import random
import time

CLEAR = "clear" if os.name == "posix" else "cls"
W, H = 15, 9
ROCKS = 12
FOG_ROWS = [2, 4, 6]  # fog rows creep from left each turn


def clear():
    os.system(CLEAR)


def new_rocks(boat, beam=()):
    rocks = set()
    tries = 0
    while len(rocks) < ROCKS and tries < 500:
        tries += 1
        x, y = random.randrange(W), random.randrange(H)
        if (x, y) == (boat["x"], boat["y"]) or (x, y) in beam:
            continue
        rocks.add((x, y))
    return rocks


def beam_hits_home(beam, fog):
    """Beam = list of (x, y) cells; wins if final cell is x == W-1 and not fog."""
    if not beam:
        return False
    x, y = beam[-1]
    return x == W - 1 and (x, y) not in fog


def trace_beam(beam_dir, light):
    """Trace beam until it leaves the grid."""
    path = []
    x, y = light["x"], light["y"]
    dx, dy = beam_dir
    while 0 <= x + dx < W and 0 <= y + dy < H:
        x += dx
        y += dy
        path.append((x, y))
    return path


def draw(light, rocks, fog, msg, score, turn):
    clear()
    print("  FOG HARBOR  |  turn %d  |  score %d" % (turn, score))
    print("  Steer the beam (arrows/wasd) past rocks and fog to reach the buoy >>")
    print("  B = beam   @ = boat   # = rock   ~ = fog   Q = quit")
    print()
    beam = trace_beam(CUR_DIR, light)
    hit = set(beam)
    print("+" + "-" * (W * 2 + 1) + "+")
    for y in range(H):
        row = "|"
        for x in range(W):
            if (x, y) == (light["x"], light["y"]):
                row += " @"
            elif (x, y) in hit:
                row += " B"
            elif (x, y) in rocks:
                row += " #"
            elif (x, y) in fog:
                row += " ~"
            elif x == W - 1:
                row += " >"
            else:
                row += " ."
        row += "|"
        print(row)
    print("+" + "-" * (W * 2 + 1) + "+")
    if msg:
        print(msg)


def fog_grow(fog, turn):
    """Fog creeps in from the left on its rows, one extra cell every 2 turns."""
    fog.clear()
    reach = turn // 2 + 1
    for y in FOG_ROWS:
        for x in range(min(reach, W - 1)):
            fog.add((x, y))


DIRS = {
    "w": (0, -1), "a": (-1, 0), "s": (0, 1), "d": (1, 0),
    "\x1b[A": (0, -1), "\x1b[D": (-1, 0), "\x1b[B": (0, 1), "\x1b[C": (1, 0),
}

CUR_DIR = (1, 0)


def read_key():
    import sys, termios, tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
        if not ch:
            return
        if ch == "\x1b":
            ch += sys.stdin.read(2)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def main():
    global CUR_DIR
    random.seed()
    light = {"x": 0, "y": H // 2}
    rocks = new_rocks(light)
    fog = set()
    score = 0
    turn = 1
    msg = ""
    turned = False
    while True:
        fog_grow(fog, turn)
        beam = trace_beam(CUR_DIR, light)
        if turned and beam_hits_home(beam, fog):
            score += 10
            msg = "The beam found the buoy! +10  (new night begins)"
            light = {"x": random.randrange(3), "y": random.randrange(H)}
            rocks = new_rocks(light, trace_beam(CUR_DIR, light))
            turn += 1
            CUR_DIR = (1, 0)
            turned = False
            time.sleep(1.2)
            continue
        draw(light, rocks, fog, msg, score, turn)
        msg = ""
        print()
        print("Beam direction (w/a/s/d): ", end="", flush=True)
        k = (read_key() or "q").lower()
        print(k)
        if k == "q":
            print()
            print("Fog swallowed the light. Final score: %d" % score)
            time.sleep(2)
            return
        if k in DIRS:
            CUR_DIR = DIRS[k]
            turned = True
        # rocks: beam blocked, small penalty and reroll rocks
        blocked = [c for c in trace_beam(CUR_DIR, light) if c in rocks]
        if blocked:
            score = max(0, score - 1)
            msg = "Beam hit a rock! -1  (rocks drift away)"
            rocks = new_rocks(light, trace_beam(CUR_DIR, light))
            time.sleep(1.0)


if __name__ == "__main__":
    main()
