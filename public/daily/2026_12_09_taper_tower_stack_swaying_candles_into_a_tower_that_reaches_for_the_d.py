# Daily Terminal Drop
# Date: 2026-12-09
# Title: Taper Tower: Stack swaying candles into a tower that reaches for the dark

#!/usr/bin/env python3
"""Taper Tower: stack swaying candles into a tower that reaches for the dark.

A candle slides side to side above your tower. Press SPACE to drop it.
Land it flush on the candle below and it keeps its full width; land it
crooked and the overhang is sheared off. Miss entirely and the tower
ends. Every candle you add makes the next one swing faster.
"""
import os
import random
import select
import sys
import termios
import time
import tty

W = 26          # board width in columns
H = 16          # rows drawn at once
VIEW = 7        # tower rows visible below the swinging candle
R_TOP = H - 1 - VIEW   # fixed screen row of the newest tower candle

CLEAR = "\033[2J\033[H"
HIDE = "\033[?25l"
SHOW = "\033[?25h"
RESET = "\033[0m"
BOLD = "\033[1m"


def color(n):
    return "\033[38;5;%dm" % n


class Block:
    __slots__ = ("x", "w", "hue")

    def __init__(self, x, w, hue):
        self.x = float(x)
        self.w = int(w)
        self.hue = hue


def make_tower():
    return [Block(W // 2 - 3, 6, 0)]


def draw(tower, cur, score, best, msg):
    """Render the tower (camera follows the top), the swinging candle, HUD."""
    scroll = max(0, len(tower) - VIEW)
    rows = [[" "] * W for _ in range(H)]

    for i, b in enumerate(tower):
        r = R_TOP + (len(tower) - 1 - i) - scroll
        if 0 <= r < H:
            ch = "#" if i == len(tower) - 1 else "="
            for c in range(int(b.x), min(int(b.x) + b.w, W)):
                rows[r][c] = ch

    if cur is not None:
        cr = R_TOP - 1
        for c in range(int(cur.x), min(int(cur.x) + cur.w, W)):
            rows[cr][c] = "#"
        rows[cr - 1][min(int(cur.x) + cur.w // 2, W - 1)] = "*"
    else:
        rows[R_TOP - 1][min(int(tower[-1].x) + tower[-1].w // 2, W - 1)] = "*"

    out = [CLEAR]
    out.append("  %sTAPER TOWER%s   score %s%d%s   best %d\n"
               % (color(220) + BOLD, RESET, color(220), score, RESET, best))
    for r in rows:
        line = "".join(r)
        line = line.replace("#", color(209) + "#" + RESET)
        line = line.replace("=", color(202) + "=" + RESET)
        line = line.replace("*", color(226) + "*" + RESET)
        out.append("  |" + line + "|\n")
    out.append("\n  " + msg + "\n")
    sys.stdout.write("".join(out))
    sys.stdout.flush()


def read_key(timeout):
    """Return a single character if one arrives within timeout, else None."""
    ready, _, _ = select.select([sys.stdin], [], [], timeout)
    if not ready:
        return None
    return sys.stdin.read(1)


def wait_for_restart():
    """Game-over screen loop; returns the key the player pressed."""
    while True:
        k = read_key(0.2)
        if k is not None:
            return k


def main():
    random.seed()
    best_path = os.path.expanduser("~/.taper_tower_best")
    best = 0
    try:
        with open(best_path, "r") as fh:
            best = int(fh.read().strip() or 0)
    except (OSError, ValueError):
        best = 0

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    score = 0
    tower = make_tower()
    cur = Block(0, tower[-1].w, 1)
    direction = 1
    speed = 9.0          # columns per second
    msg = "Press SPACE to drop.  Q to quit."
    last = time.time()
    quit_game = False

    try:
        tty.setraw(fd)
        sys.stdout.write(HIDE)
        while not quit_game:
            now = time.time()
            dt = min(now - last, 0.1)
            last = now

            # swing the candle
            cur.x += direction * speed * dt
            if cur.x <= 0:
                cur.x = 0.0
                direction = 1
            elif cur.x + cur.w >= W:
                cur.x = float(W - cur.w)
                direction = -1

            draw(tower, cur, score, best, msg)
            key = read_key(0.03)
            if key is None:
                continue
            if key in ("q", "Q", "\x03", "\x1b"):
                break
            if key not in (" ", "\r", "\n"):
                continue

            # drop: overlap with the candle below
            top = tower[-1]
            lo = int(max(cur.x, top.x))
            hi = int(min(cur.x + cur.w, top.x + top.w))
            if hi - lo <= 0:
                msg = ("%sThe candle missed the tower. It goes out.%s"
                       "  R to rebuild, Q to quit." % (color(203), RESET))
                draw(tower, None, score, best, msg)
                k = wait_for_restart()
                if k in ("q", "Q", "\x03"):
                    break
                score = 0
                tower = make_tower()
                cur = Block(0, tower[-1].w, 1)
                direction = 1
                speed = 9.0
                msg = "Press SPACE to drop.  Q to quit."
                last = time.time()
                continue

            if abs(cur.x - top.x) < 0.5 and cur.w == top.w:
                new = Block(top.x, top.w, (score + 1) % 12)
                msg = "%sPerfect! The flame stands straight.%s" % (color(114), RESET)
                score += 2
            else:
                new = Block(lo, hi - lo, (score + 1) % 12)
                score += 1
                msg = "Steady. Keep stacking."
            tower.append(new)

            if new.w <= 1:
                msg = ("%sThe tower is too thin to hold another candle.%s"
                       "  R to rebuild, Q to quit." % (color(203), RESET))
                draw(tower, None, score, best, msg)
                k = wait_for_restart()
                if k in ("q", "Q", "\x03"):
                    break
                score = 0
                tower = make_tower()
                cur = Block(0, tower[-1].w, 1)
                direction = 1
                speed = 9.0
                msg = "Press SPACE to drop.  Q to quit."
                last = time.time()
                continue

            speed = min(speed + 0.55, 26.0)
            cur = Block(0, new.w, (score + 2) % 12)
            direction = 1 if score % 2 == 0 else -1
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
        sys.stdout.write(SHOW + RESET + CLEAR)
        sys.stdout.flush()

    if score > best:
        best = score
        try:
            with open(best_path, "w") as fh:
                fh.write(str(best))
        except OSError:
            pass
    print("Taper Tower: you stacked %d candles. Best: %d." % (score, best))


if __name__ == "__main__":
    main()
