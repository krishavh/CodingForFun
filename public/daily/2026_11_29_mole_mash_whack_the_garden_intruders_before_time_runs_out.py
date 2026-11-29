# Daily Terminal Drop
# Date: 2026-11-29
# Title: Mole Mash: Whack the garden intruders before time runs out

# Daily Terminal Drop
#!/usr/bin/env python3
"""MOLE MASH - whap the moles before they duck!

Moles pop up in a 4x4 garden grid.
Each mole shows a number 1-9.
Press the number to mash that mole.
Golden moles are worth 3, grey moles 1.
Empty whacks cost 2 seconds.
Mash 25 moles of score before time runs out!
"""
import os
import random
import sys
import time

GRID = 4
TARGET = 25
START_TIME = 45.0
GOLD_CHANCE = 0.2
POP_CHANCE = 0.35
MAX_UP = 5

KEYS = "123456789"
# key index -> (row, col) across the grid, 1..9 then skip 10
CELLS = [(r, c) for r in range(GRID) for c in range(GRID)][:9]


def clear():
    os.system("clear" if os.name == "posix" else "cls")


class Mole:
    def __init__(self):
        self.up = False
        self.gold = False
        self.life = 0.0
        self.max_life = 0.0


def draw(moles, score, time_left, msg):
    clear()
    print("MOLE MASH  |  score %d/%d  time: %4.1fs" % (score, TARGET, max(0.0, time_left)))
    print()
    print("   " + " ".join(["%d" % (c + 1) for c in range(GRID)]))
    for r in range(GRID):
        line = " %d " % (r + 1)
        for c in range(GRID):
            m = moles[r][c]
            if m.up:
                line += " " + ("(" if m.gold else "[") + "o" + (")" if m.gold else "]")
            else:
                line += " ."
        print(line)
    print()
    print("Keys 1-9: cells left-to-right, top-to-bottom")
    print(msg)


def read_key(timeout):
    import termios
    import tty
    import select
    fd = sys.stdin.fileno()
    if not sys.stdin.isatty():
        time.sleep(min(timeout, 0.1))
        return ""
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        r, _, _ = select.select([sys.stdin], [], [], timeout)
        if r:
            return sys.stdin.read(1)
        return ""
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def main():
    random.seed()
    moles = [[Mole() for _ in range(GRID)] for _ in range(GRID)]
    score = 0
    time_left = START_TIME
    msg = "Go! Press 1-9."
    last = time.time()
    won = None

    while True:
        now = time.time()
        dt = now - last
        last = now
        time_left -= dt
        if time_left <= 0 and won is None:
            won = score >= TARGET
            break

        # mole life-cycle
        up_count = sum(1 for row in moles for m in row if m.up)
        for row in moles:
            for m in row:
                if m.up:
                    m.life -= dt
                    if m.life <= 0:
                        m.up = False
        if up_count < MAX_UP and random.random() < POP_CHANCE:
            for _ in range(30):
                r = random.randrange(GRID)
                c = random.randrange(GRID)
                if not moles[r][c].up:
                    m = moles[r][c]
                    m.up = True
                    m.gold = random.random() < GOLD_CHANCE
                    m.max_life = random.uniform(0.8, 1.6)
                    m.life = m.max_life
                    break

        draw(moles, score, time_left, msg)
        key = read_key(0.1)
        if key == "q":
            won = None
            break
        if len(key) == 1 and key in KEYS:
            r, c = CELLS[int(key) - 1]
            m = moles[r][c]
            if m.up:
                pts = 3 if m.gold else 1
                score += pts
                m.up = False
                msg = "+%d!%s" % (pts, " GOLD!" if m.gold else "")
            else:
                time_left -= 2.0
                msg = "Miss! -2s"
            if score >= TARGET:
                won = True
                break
        elif key:
            msg = "? key: %s (1-9 or q)" % key

    clear()
    if won is None:
        print("Bye! Score: %d" % score)
    elif won:
        print("YOU WIN! Garden flattened with %d points and %.1fs left!" %
              (score, max(0.0, time_left)))
    else:
        print("TIME! Moles won. Score: %d/%d" % (score, TARGET))
    print()


if __name__ == "__main__":
    main()
