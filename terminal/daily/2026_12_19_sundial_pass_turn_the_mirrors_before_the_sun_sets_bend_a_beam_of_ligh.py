# Daily Terminal Drop
# Date: 2026-12-19
# Title: Sundial Pass: Turn the mirrors before the sun sets: Bend a beam of light across three stone terraces

#!/usr/bin/env python3
"""Sundial Pass: turn the mirrors so the low sun reaches the signal gate."""

import random
import sys

CLEAR = "\033[2J\033[H"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GOLD = "\033[38;5;221m"
AMBER = "\033[38;5;214m"
SKY = "\033[38;5;68m"
STONE = "\033[38;5;244m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203m"

W, H = 9, 7
LEVELS = [(4, 2), (5, 3), (6, 3)]  # (mirrors, wrong mirrors)

def reflect(ch, d):
    dx, dy = d
    if ch == "/":
        return (-dy, -dx)
    return (dy, dx)


def left(d):
    return (d[1], -d[0])


def right(d):
    return (-d[1], d[0])


def char_for(d, nd):
    return "/" if reflect("/", d) == nd else "\\"


def trace(mirrors, blocks, target, entry_row, w, h):
    x, y = 0, entry_row
    d = (1, 0)
    cells = []
    for _ in range(400):
        if not (0 <= x < w and 0 <= y < h):
            return cells, False
        if (x, y) in blocks:
            cells.append((x, y))
            return cells, False
        cells.append((x, y))
        if (x, y) == target:
            return cells, True
        if (x, y) in mirrors:
            d = reflect(mirrors[(x, y)], d)
        x, y = x + d[0], y + d[1]
    return cells, False


def generate(rng, k, wrong):
    for _ in range(800):
        used = set()
        mirrors = {}
        x, y = -1, rng.randrange(H)
        entry_row = y
        d = (1, 0)
        ok = True
        turns = 0
        while turns < k:
            nx, ny = x + d[0], y + d[1]
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in used:
                ok = False
                break
            x, y = nx, ny
            used.add((x, y))
            if turns < k and rng.random() < 0.55:
                nd = left(d) if rng.random() < 0.5 else right(d)
                ex, ey = x + nd[0], y + nd[1]
                if 0 <= ex < W and 0 <= ey < H and (ex, ey) not in used:
                    mirrors[(x, y)] = char_for(d, nd)
                    d = nd
                    turns += 1
        if not ok or turns < k:
            continue
        steps = rng.randint(1, 3)
        tx, ty = x + d[0] * steps, y + d[1] * steps
        if not (0 <= tx < W and 0 <= ty < H):
            continue
        bad = False
        for i in range(1, steps + 1):
            c = (x + d[0] * i, y + d[1] * i)
            if c in used or c in mirrors:
                bad = True
            used.add(c)
        if bad:
            continue
        target = (tx, ty)
        solution = dict(mirrors)
        cells, hit = trace(solution, set(), target, 0, W, H)
        if not hit:
            continue
        blocks = set()
        for _ in range(rng.randint(2, 5)):
            bx, by = rng.randrange(W), rng.randrange(H)
            if (bx, by) not in used:
                blocks.add((bx, by))
        cells, hit = trace(solution, blocks, target, 0, W, H)
        if not hit:
            continue
        keys = sorted(mirrors)
        rng.shuffle(keys)
        flipped = 0
        for i, key in enumerate(keys):
            if i < wrong or rng.random() < 0.5:
                mirrors[key] = "\\" if mirrors[key] == "/" else "/"
                flipped += 1
        if flipped < 2:
            continue
        labels = {}
        for i, key in enumerate(sorted(mirrors)):
            labels[key] = chr(ord("A") + i)
        return {
            "mirrors": mirrors,
            "blocks": blocks,
            "target": target,
            "labels": labels,
            "allowed": flipped + 2,
            "entry_row": entry_row,
        }
    return generate(rng, k, wrong)


def draw(level, entry_row, cells, hit, moves_left, note):
    beam = set(cells)
    out = [f"{BOLD}{GOLD}Sundial Pass{RESET}  {DIM}sunbeam -> signal gate{RESET}"]
    out.append("")
    for y in range(H):
        row = []
        for x in range(W):
            c = (x, y)
            if c == level["target"]:
                ch = f"{GREEN}*{RESET}"
            elif c in level["blocks"]:
                ch = f"{STONE}#{RESET}"
            elif c in level["mirrors"]:
                ch = f"{AMBER}{level['labels'][c]}{RESET}"
            elif c in beam:
                ch = f"{SKY}:{RESET}"
            else:
                ch = f"{DIM}.{RESET}"
            row.append(ch)
        out.append("  " + " ".join(row) + (f"   {GOLD}<-- sun enters here{RESET}" if y == entry_row else ""))
    out.append("")
    out.append("  " + "  ".join(
        f"{AMBER}{level['labels'][c]}{RESET}{level['mirrors'][c]}" for c in sorted(level["mirrors"])
    ))
    out.append("")
    status = f"{GREEN}THE GATE BURNS GOLD.{RESET}" if hit else f"{SKY}beam found its way.{RESET}"
    out.append(f"  {status}   moves left: {BOLD}{moves_left}{RESET}")
    if note:
        out.append("  " + note)
    out.append("")
    out.append(f"  {DIM}type a letter to turn that mirror, 'r' to redraw, 'q' to quit{RESET}")
    print(CLEAR + "\n".join(out))


def play(seed=None):
    rng = random.Random(seed)
    print(CLEAR + f"{BOLD}{GOLD}Sundial Pass{RESET}: turn the mirrors so the low sun "
                 f"reaches the {GREEN}*{RESET} signal gate.")
    input(f"{DIM}Press Enter to raise the shutters...{RESET}")
    for idx, (k, wrong) in enumerate(LEVELS, 1):
        level = generate(rng, k, wrong)
        entry_row = level["entry_row"]
        moves = level["allowed"]
        note = "Sun climbs the east wall. Bend every beam."
        while True:
            cells, hit = trace(level["mirrors"], level["blocks"], level["target"], entry_row, W, H)
            draw(level, entry_row, cells, hit, moves, note)
            if hit:
                msg = "Press Enter to finish..." if idx == len(LEVELS) else f"Press Enter for board {idx+1}/{len(LEVELS)}..."
                input(f"{GREEN}Gate lit! {RESET}{msg}")
                break
            if moves <= 0:
                note = f"{RED}The sun set before the gate caught fire.{RESET}"
                draw(level, entry_row, cells, False, 0, note)
                return
            raw = input("  > ").strip()
            if raw in ("q", "quit"):
                print("  Shutters closed.")
                return
            if raw == "" or raw == "r":
                note = ""
                continue
            ch = raw.upper()
            key = None
            for cell, letter in level["labels"].items():
                if letter == ch:
                    key = cell
                    break
            if key is None:
                note = f"  no mirror called {ch}."
                continue
            level["mirrors"][key] = "\\" if level["mirrors"][key] == "/" else "/"
            moves -= 1
            note = f"  turned {ch}."
    print(CLEAR + f"{GOLD}{BOLD}All three gates burn gold.{RESET}\n"
                 f"The village sees you from the ridge. Well done, lamplighter.\n")


if __name__ == "__main__":
    try:
        play()
    except (KeyboardInterrupt, EOFError):
        print("\n  Shutters closed.")
