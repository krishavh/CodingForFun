# Daily Terminal Drop
# Date: 2026-12-11
# Title: Signal Rain: Catch falling fragments in their matching buffer lanes

#!/usr/bin/env python3
"""Signal Rain: catch falling code fragments in matching buffer slots."""

import random
import sys
import termios
import time
import tty
import os

W = 11            # columns (odd, center at 5)
H = 14            # rows of sky
LANES = W
SYMBOLS = "@#$%&*+?"

ATTRACT = """
    S I G N A L   R A I N
  Falling fragments of a broken
  transmission drift from the sky.
  Catch each one in its matching
  buffer slot before the signal dies.

  arrow keys / a d  = move the magnet arm
  q                 = quit
"""


class Piece:
    def __init__(self, turn):
        self.col = random.randrange(LANES)
        self.row = 0
        self.sym = random.choice(SYMBOLS)
        # faster as the run goes on
        self.speed = 1 + min(turn // 6, 2)

    def step(self):
        self.row += 1
        return self.row >= H


class Game:
    def __init__(self):
        self.arm = LANES // 2
        self.pieces = []
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.life = 3
        self.turn = 0
        self.msg = ""

    def spawn(self):
        # never two pieces on the same column at the top
        cols = {p.col for p in self.pieces if p.row == 0}
        free = [c for c in range(LANES) if c not in cols]
        if free:
            p = Piece(self.turn)
            p.col = random.choice(free)
            p.sym = random.choice(SYMBOLS)
            self.pieces.append(p)

    def catch(self, p):
        if p.col == self.arm:
            self.score += 1 + self.streak
            self.streak += 1
            self.best_streak = max(self.best_streak, self.streak)
            self.msg = "caught %s (+%d)" % (p.sym, 1 + max(0, self.streak - 1))
            return True
        self.streak = 0
        self.life -= 1
        self.msg = "MISSED %s  arm was on lane %d" % (p.sym, self.arm)
        return False

    def grid(self):
        sky = [[" "] * LANES for _ in range(H)]
        for p in self.pieces:
            if p.row < H:
                sky[p.row][p.col] = p.sym
        lines = []
        for r in range(H):
            lines.append("  |" + "".join(sky[r]) + "|")
        lines.append("  |" + "-" * LANES + "|")
        armrow = [" "] * LANES
        armrow[self.arm] = "^"
        lines.append("  |" + "".join(armrow) + "| magnet arm")
        lines.append("  |" + "-" * LANES + "|")
        lines.append("   score %d   streak %d (best %d)   shields %d"
                     % (self.score, self.streak, self.best_streak, self.life))
        lines.append("   " + self.msg)
        return "\n".join(lines)


def key(timeout=0.22):
    fd = sys.stdin.fileno()
    if not os.isatty(fd):
        # non-interactive (piped input): advance the game on any byte, "" otherwise
        import select
        r, _, _ = select.select([fd], [], [], 0)
        return sys.stdin.read(1) if r else ""
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        r, _, _ = select_input(fd, timeout)
        if r:
            return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ""


def select_input(fd, timeout):
    import select
    return select.select([fd], [], [], timeout)


def main():
    random.seed()
    print(ATTRACT)
    time.sleep(1.2)
    g = Game()
    drop_every = 4
    os.system("clear")
    while g.life > 0:
        g.turn += 1
        if g.turn % drop_every == 1:
            g.spawn()
        c = key()
        if c in ("q", "Q"):
            print("signal closed. score %d." % g.score)
            return
        if c == "\x1b":
            c2 = key(0.02)
            c3 = key(0.02) if c2 == "[" else ""
            c = {"D": "a", "C": "d"}.get(c3, "")
        if c in ("a", "A", "j", "J"):
            g.arm = max(0, g.arm - 1)
        elif c in ("d", "D", "l", "L"):
            g.arm = min(LANES - 1, g.arm + 1)
        landed = []
        for p in g.pieces:
            if p.step():
                landed.append(p)
        for p in landed:
            g.catch(p)
            g.pieces.remove(p)
        os.system("clear")
        print(g.grid())
        if g.life <= 0:
            break
        # gentle ramp: drop a bit faster every 12 turns
        drop_every = max(2, 4 - g.turn // 12)
        time.sleep(0.18)
    print()
    print("  signal lost.")
    print("  fragments caught: %d   best streak: %d" % (g.score, g.best_streak))
    if g.score >= 40:
        print("  the message came through clear.")
    elif g.score >= 15:
        print("  partial reconstruction. try again tonight.")
    else:
        print("  static only. tune the arm sooner.")


if __name__ == "__main__":
    main()
