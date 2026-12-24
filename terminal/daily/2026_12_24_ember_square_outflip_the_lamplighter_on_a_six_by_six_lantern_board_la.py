# Daily Terminal Drop
# Date: 2026-12-24
# Title: Ember Square: Outflip the lamplighter on a six-by-six lantern board: Lantern Duel

#!/usr/bin/env python3
"""Ember Square: outflip the lamplighter on a six-by-six board of lantern tokens."""

import sys
import time

USE_COLOR = sys.stdout.isatty()
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
AMBER = "\033[38;5;214m"
VIOLET = "\033[38;5;141m"
GOLD = "\033[38;5;221m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203m"
SLATE = "\033[38;5;244m"

SUN = "O"
MOON = "X"
EMPTY = "."
SIZE = 6
COLS = "abcdef"
DIRS = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))

WEIGHT = (
    (9, -3, 2, 2, -3, 9),
    (-3, -4, 1, 1, -4, -3),
    (2, 1, 0, 0, 1, 2),
    (2, 1, 0, 0, 1, 2),
    (-3, -4, 1, 1, -4, -3),
    (9, -3, 2, 2, -3, 9),
)


def paint(code, text):
    return f"{code}{text}{RESET}" if USE_COLOR else text


def other(p):
    return MOON if p == SUN else SUN


def start_board():
    b = [[EMPTY] * SIZE for _ in range(SIZE)]
    b[2][2], b[3][3] = SUN, SUN
    b[2][3], b[3][2] = MOON, MOON
    return b


def captures(board, r, c, p):
    if board[r][c] != EMPTY:
        return []
    out = []
    for dr, dc in DIRS:
        rr, cc = r + dr, c + dc
        line = []
        while 0 <= rr < SIZE and 0 <= cc < SIZE and board[rr][cc] == other(p):
            line.append((rr, cc))
            rr += dr
            cc += dc
        if line and 0 <= rr < SIZE and 0 <= cc < SIZE and board[rr][cc] == p:
            out.extend(line)
    return out


def legal_moves(board, p):
    return [(r, c) for r in range(SIZE) for c in range(SIZE) if captures(board, r, c, p)]


def place(board, r, c, p):
    for rr, cc in captures(board, r, c, p):
        board[rr][cc] = p
    board[r][c] = p


def tile_diff(board, p):
    mine = sum(row.count(p) for row in board)
    theirs = sum(row.count(other(p)) for row in board)
    return mine - theirs


def evaluate(board, p):
    s = 0
    o = other(p)
    for r in range(SIZE):
        for c in range(SIZE):
            if board[r][c] == p:
                s += WEIGHT[r][c]
            elif board[r][c] == o:
                s -= WEIGHT[r][c]
    return s + 2 * (len(legal_moves(board, p)) - len(legal_moves(board, o)))


def negamax(board, p, depth, alpha, beta):
    moves = legal_moves(board, p)
    if not moves:
        if not legal_moves(board, other(p)):
            return tile_diff(board, p) * 100
        if depth == 0:
            return evaluate(board, p)
        return -negamax(board, other(p), depth - 1, -beta, -alpha)
    if depth == 0:
        return evaluate(board, p)
    best = -10 ** 9
    for r, c in moves:
        nb = [row[:] for row in board]
        place(nb, r, c, p)
        v = -negamax(nb, other(p), depth - 1, -beta, -alpha)
        if v > best:
            best = v
        if v > alpha:
            alpha = v
        if alpha >= beta:
            break
    return best


def pick_move(board, p, sharp):
    moves = legal_moves(board, p)
    if not sharp:
        return max(moves, key=lambda m: (WEIGHT[m[0]][m[1]] + len(captures(board, m[0], m[1], p)), -m[0], -m[1]))
    best, best_v = None, -10 ** 9
    for r, c in moves:
        nb = [row[:] for row in board]
        place(nb, r, c, p)
        v = -negamax(nb, other(p), 3, -10 ** 9, 10 ** 9) - WEIGHT[r][c] * 0.01
        if v > best_v:
            best_v = v
            best = (r, c)
    return best


def show(board, hint=()):
    if USE_COLOR:
        sys.stdout.write("\033[2J\033[H")
    print(paint(GOLD + BOLD, "   E M B E R   S Q U A R E") + paint(SLATE, "   6 x 6 lantern board\n"))
    print(paint(SLATE, "     " + "   ".join(COLS)))
    print(paint(SLATE, "   +" + "---+" * SIZE))
    for r in range(SIZE):
        cells = []
        for c in range(SIZE):
            v = board[r][c]
            if v == SUN:
                cells.append(paint(AMBER + BOLD, " O "))
            elif v == MOON:
                cells.append(paint(VIOLET, " X "))
            elif (r, c) in hint:
                cells.append(paint(DIM, " + "))
            else:
                cells.append(" . ")
        print(paint(SLATE, f" {r + 1} |") + "|".join(cells) + paint(SLATE, "|"))
    print(paint(SLATE, "   +" + "---+" * SIZE))
    print(paint(SLATE, "     " + "   ".join(COLS)))


def tally(board):
    a = sum(row.count(SUN) for row in board)
    b = sum(row.count(MOON) for row in board)
    return a, b


def say(text):
    print(paint(RED, "! ") + text)


def play(sharp):
    board = start_board()
    history = []
    print(paint(GOLD, "You are ") + paint(AMBER + BOLD, "O") + paint(GOLD, ", the lamplighter is ") + paint(VIOLET, "X") + paint(GOLD, "."))
    print(paint(SLATE, "Move: name a square, like c4. Type help, undo or quit."))
    print(paint(SLATE, "A move flips every lit lantern in a straight line."))
    time.sleep(0.4)
    passes = 0
    while True:
        moves = legal_moves(board, SUN)
        hint = set(moves)
        show(board, hint)
        a, b = tally(board)
        print(paint(SLATE, f"  O {a}    X {b}    squares left {len(moves)}"))
        if not moves:
            if not legal_moves(board, MOON):
                break
            print(paint(SLATE, "  No square for O. The lamplighter moves again."))
            passes += 1
            if passes > 2:
                break
            board_ai = [row[:] for row in board]
            r, c = pick_move(board_ai, MOON, sharp)
            history.append([row[:] for row in board])
            place(board, r, c, MOON)
            print(paint(SLATE, f"  The lamplighter plays {COLS[c]}{r + 1}."))
            passes = 0
            continue
        passes = 0
        try:
            raw = input(paint(AMBER, "  your move > ")).strip().lower()
        except EOFError:
            print(paint(SLATE, "\n  The lamp is trimmed. Good night."))
            return
        if raw in ("quit", "q", "exit"):
            print(paint(SLATE, "  The square goes dark. Good night."))
            return
        if raw in ("help", "?", "h"):
            print(paint(SLATE, "  Type a square like c4 or a1. Corners are strong."))
            print(paint(SLATE, "  undo takes back a move. quit leaves the board."))
            continue
        if raw in ("undo", "u"):
            if history:
                board = history.pop()
            else:
                say("Nothing to undo yet.")
            continue
        if len(raw) < 2 or raw[0] not in COLS or not raw[1:].isdigit():
            say("Give a square like c4.")
            continue
        cidx, ridx = COLS.index(raw[0]), int(raw[1:]) - 1
        if not (0 <= ridx < SIZE) or (ridx, cidx) not in hint:
            if 0 <= ridx < SIZE:
                say("That square does not flip anything. Look for a +.")
            else:
                say("Rows run 1 to 6.")
            continue
        history.append([row[:] for row in board])
        got = len(captures(board, ridx, cidx, SUN))
        place(board, ridx, cidx, SUN)
        print(paint(SLATE, f"  O plays {raw}. {got} lantern{'s' if got != 1 else ''} flip."))
        if not legal_moves(board, MOON):
            if not legal_moves(board, SUN):
                break
            print(paint(SLATE, "  The lamplighter has no move. O goes again."))
            continue
        board_ai = [row[:] for row in board]
        r, c = pick_move(board_ai, MOON, sharp)
        place(board, r, c, MOON)
        print(paint(SLATE, f"  X plays {COLS[c]}{r + 1}."))
    show(board)
    a, b = tally(board)
    if a > b:
        print(paint(GOLD + BOLD, f"  O wins {a} to {b}. The square glows amber."))
    elif b > a:
        print(paint(VIOLET, f"  X wins {b} to {a}. The lamplighter grins."))
    else:
        print(paint(SLATE, f"  Even at {a} to {b}. The lamps flicker."))
    print(paint(SLATE, "  Play again to relight the board."))


def main():
    print(paint(GOLD + BOLD, "EMBERSQUARE") + paint(SLATE, "  a lantern duel on a 6 x 6 board"))
    print(paint(SLATE, "Flipping lanterns wins the square. Make a line of two or more."))
    try:
        raw = input(paint(AMBER, "Opponent: 1) Dusk (easy)  2) Midnight (sharp)  [2] > ")).strip()
    except EOFError:
        raw = "2"
    sharp = raw != "1"
    play(sharp)


if __name__ == "__main__":
    main()
