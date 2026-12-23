# Daily Terminal Drop
# Date: 2026-12-23
# Title: Tidewright: Lay drift arrows so one paper boat slips past the reef to the gate: Drift Channel

#!/usr/bin/env python3
"""Tidewright: lay drift arrows on the water so one paper boat slips past the reef to the harbour gate."""

import sys
import time

USE_COLOR = sys.stdout.isatty()
RESET = "\033[0m"
BOLD = "\033[1m"
SLATE = "\033[38;5;240m"
AMBER = "\033[38;5;221m"
GOLD = "\033[38;5;214m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203m"
CYAN = "\033[38;5;80m"
INV = "\033[7m"

ARROWS = "^>v<"
STEP = {"^": (-1, 0), ">": (0, 1), "v": (1, 0), "<": (0, -1)}
TURN = {"^": ">", ">": "v", "v": "<", "<": "^"}

LEVELS = [
    {
        "name": "the slipway",
        "grid": [
            "######",
            "#S..*#",
            "#.##.#",
            "#..E.#",
            "######",
        ],
        "start": (1, 1),
        "exit": (3, 3),
        "pearls": [(1, 4)],
    },
    {
        "name": "the cross-tides",
        "grid": [
            "#########",
            "#S.....*#",
            "#.#####.#",
            "#.#...#.#",
            "#.#.#.#.#",
            "#.......#",
            "####E####",
        ],
        "start": (1, 1),
        "exit": (6, 4),
        "pearls": [(1, 7), (5, 4)],
    },
    {
        "name": "the drift lane",
        "grid": [
            "#########",
            "#S......#",
            "#.#.#.#.#",
            "#.......#",
            "#.#.#.#.#",
            "#.>>>>>.#",
            "#.#.#.#.#",
            "#.....E.#",
            "#########",
        ],
        "start": (1, 1),
        "exit": (7, 7),
        "pearls": [(7, 1), (5, 7)],
    },
    {
        "name": "the outer bar",
        "grid": [
            "#############",
            "#S..........#",
            "#.#.#.#.#.#.#",
            "#...........#",
            "#.#.#.#.#.#.#",
            "#.>>>>>>>>>.#",
            "#.#.#.#.#.#.#",
            "#...........#",
            "#.#.#.#.#.#.#",
            "#...........#",
            "#.#.#.#.#.#.#",
            "#...........#",
            "#############",
        ],
        "start": (1, 1),
        "exit": (11, 11),
        "pearls": [(9, 1), (9, 9)],
    },
]


def paint(code, text):
    return code + text + RESET if USE_COLOR else text


def clear():
    if USE_COLOR:
        sys.stdout.write("\033[2J\033[H")
    else:
        print()
    sys.stdout.flush()


def read_key():
    """One key from a real terminal; a whole token when input is piped."""
    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            raise EOFError
        token = line.strip().lower()
        if token == "":
            return "run"
        return {"w": "up", "a": "left", "s": "down", "d": "right", "space": "place",
                "r": "run", "c": "clear", "q": "quit"}.get(token, token)
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            nxt = sys.stdin.read(2)
            return {"[A": "up", "[B": "down", "[C": "right", "[D": "left"}.get(nxt, "")
        if ch in "\r\n":
            return "run"
        if ch == " ":
            return "place"
        return {"w": "up", "a": "left", "s": "down", "d": "right", "r": "run",
                "c": "clear", "q": "quit", "\x03": "quit"}.get(ch.lower(), "")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def render(level, arrows, cursor, visited, status, header):
    grid = level["grid"]
    clear()
    print("  " + paint(SLATE, header))
    for r, row in enumerate(grid):
        out = []
        for col, ch in enumerate(row):
            pos = (r, col)
            if ch == "#":
                s = paint(SLATE, "##")
            elif pos in arrows:
                s = paint(AMBER + BOLD, arrows[pos] + " ")
            elif ch in ARROWS:
                s = paint(CYAN + BOLD, ch + " ")
            elif ch == "S":
                s = paint(GREEN + BOLD, "S ")
            elif ch == "E":
                s = paint(GOLD + BOLD, "E ")
            elif ch == "*":
                s = paint(GOLD, "* ")
            elif pos in visited:
                s = paint(SLATE, "~ ")
            else:
                s = paint(SLATE, ". ")
            if pos == cursor:
                s = INV + s + RESET
            out.append(s)
        print("  " + "".join(out).rstrip())
    print()
    print("  " + status)
    sys.stdout.flush()


def simulate(level, arrows):
    grid = level["grid"]
    rows, cols = len(grid), len(grid[0])
    pos = level["start"]
    pearls = set(level["pearls"])
    got = set()
    visited = []
    seen = set()
    while True:
        if pos in seen:
            return {"ok": False, "reason": "loop", "trace": visited}
        seen.add(pos)
        visited.append(pos)
        if pos in pearls:
            got.add(pos)
        if pos == level["exit"]:
            if got == pearls:
                return {"ok": True, "reason": "gate", "trace": visited}
            return {"ok": False, "reason": "gate", "trace": visited,
                    "missing": len(pearls - got)}
        ch = grid[pos[0]][pos[1]]
        direction = arrows.get(pos) or (ch if ch in ARROWS else None)
        if not direction:
            return {"ok": False, "reason": "dead", "trace": visited}
        dr, dc = STEP[direction]
        nr, nc = pos[0] + dr, pos[1] + dc
        if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
            return {"ok": False, "reason": "reef", "trace": visited}
        pos = (nr, nc)


def outcome_line(result):
    if result["reason"] == "loop":
        return paint(RED, "  The tide curls back on itself; the boat circles forever.")
    if result["reason"] == "dead":
        return paint(RED, "  No arrow here. The boat drifts into still water and stops.")
    if result["reason"] == "reef":
        return paint(RED, "  The boat strikes the reef.")
    if result["reason"] == "gate":
        n = result.get("missing", 0)
        return paint(RED, "  The gate is shut. Pearl%s still on the water: %d." % ("" if n == 1 else "s", n))
    return ""


def run_boat(level, arrows, header):
    result = simulate(level, arrows)
    trace = result["trace"]
    visited = set()
    if USE_COLOR:
        for cell in trace[1:]:
            visited.add(cell)
            render(level, arrows, level["start"], visited,
                   paint(SLATE, "  the tide carries the boat..."), header)
            time.sleep(0.055)
    render(level, arrows, level["start"], visited, "", header)
    print()
    if result["ok"]:
        print(paint(GREEN + BOLD, "  The paper boat slips through the gate. %s is yours." % level["name"]))
    else:
        print(outcome_line(result))
    return result


def play(no, total_arrows):
    level = LEVELS[no]
    arrows = {}
    cursor = list(level["start"])
    rows, cols = len(level["grid"]), len(level["grid"][0])
    visited = set()

    def hdr(note=""):
        return "level %d of %d - %s   pearls: %d   arrows placed: %d%s" % (
            no + 1, len(LEVELS), level["name"], len(level["pearls"]), len(arrows), note)

    hint = paint(SLATE, "  move: arrows or wasd    place/turn: space    run: enter    clear: c    quit: q")
    while True:
        render(level, arrows, tuple(cursor), visited, hint, hdr())
        try:
            key = read_key()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if key == "quit":
            return None
        if key in ("up", "down", "left", "right"):
            dr, dc = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}[key]
            nr, nc = cursor[0] + dr, cursor[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and level["grid"][nr][nc] != "#":
                cursor = [nr, nc]
            continue
        if key == "place":
            pos = (cursor[0], cursor[1])
            ch = level["grid"][cursor[0]][cursor[1]]
            if ch in ARROWS:
                continue
            arrows[pos] = TURN[arrows[pos]] if pos in arrows else "^"
            continue
        if key == "clear":
            arrows = {}
            continue
        if key == "run":
            result = run_boat(level, arrows, hdr())
            print(paint(SLATE, "  press any key to return to the chart"))
            sys.stdout.flush()
            try:
                read_key()
            except (EOFError, KeyboardInterrupt):
                pass
            if result["ok"]:
                return total_arrows + len(arrows)
            visited = set(result["trace"]) if result["reason"] != "gate" else set()
            continue


def intro():
    clear()
    print()
    print("  " + paint(AMBER + BOLD, "T I D E W R I G H T"))
    print("  " + paint(SLATE, "a chart, a folded boat, and one long ebb"))
    print()
    print("  A paper boat waits at the dock (S) under the lantern light.")
    print("  You cannot steer it. You can only lay drift arrows on the water,")
    print("  then let the tide carry the boat where the arrows point.")
    print()
    print("  Gather every pearl (*), then slip through the harbour gate (E).")
    print("  Cyan arrows are strong currents: they cannot be changed.")
    print("  Reefs (#) and loops stop the boat. The gate stays shut if even")
    print("  one pearl is still on the water.")
    print()
    print(paint(SLATE, "  arrows / wasd: move the lantern    space: set or turn an arrow"))
    print(paint(SLATE, "  enter: run the tide    c: clear the water    q: quit"))
    print()
    print("  Press enter to take up the chart.")
    sys.stdout.flush()
    try:
        read_key()
    except (EOFError, KeyboardInterrupt):
        return False
    return True


def main():
    if not intro():
        return
    total = 0
    for no in range(len(LEVELS)):
        got = play(no, total)
        if got is None:
            clear()
            print(paint(SLATE, "  The lantern dims. The chart waits for you another night."))
            return
        total = got
    clear()
    print("  " + paint(AMBER + BOLD, "The paper boat is home."))
    print("  Four reaches of water, %d drift arrows in all." % total)
    print(paint(SLATE, "  And the tide, for once, did as it was told."))
    print()


if __name__ == "__main__":
    main()
