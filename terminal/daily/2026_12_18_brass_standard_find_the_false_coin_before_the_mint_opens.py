# Daily Terminal Drop
# Date: 2026-12-18
# Title: Brass Standard: Find the false coin before the mint opens

# Daily Terminal Drop
# Date: 2026-12-18
# Title: Brass Standard: Find the false coin before the mint opens

#!/usr/bin/env python3
"""Brass Standard: find the false coin on the balance before the mint opens."""

import random
import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GOLD = "\033[38;5;221m"
AMBER = "\033[38;5;214m"
GREEN = "\033[38;5;107m"
RED = "\033[38;5;203m"
SLATE = "\033[38;5;244m"

COINS = "ABCDEFGH"
ROUNDS = 3
TRIES = 3
BASE = 20
ODD = 6


def tint(text, color):
    return color + text + RESET


def title_card():
    print(tint("\n  ---------------------------------------------------", SLATE))
    print(tint("   B R A S S   S T A N D A R D", GOLD + BOLD))
    print(tint("   Find the false coin before the mint opens.", AMBER))
    print(tint("  ---------------------------------------------------\n", SLATE))
    print("  Eight coins, stamped A to H. One is false:")
    print("  either a little heavier or a little lighter")
    print("  than the rest. The brass balance tells you")
    print("  which pan sinks, or when it holds level.\n")
    print("  You have %d weighings per round, %d rounds." % (TRIES, ROUNDS))
    print("  Weigh equal counts on each pan:  AB vs CD")
    print("  Guess any time:  guess A   (or just type A)")


def balance_art(left, right):
    pan_l = "| " + " ".join(left).center(9) + " |"
    pan_r = "| " + " ".join(right).center(9) + " |"
    bar = "-" * 11
    print("")
    print("    " + "+" + bar + "+" + " " * 18 + "+" + bar + "+")
    print("    " + tint(pan_l, GOLD) + tint("  ==============", AMBER) + "  " + tint(pan_r, GOLD))
    print("    " + "+" + bar + "+" + " " * 18 + "+" + bar + "+")
    print("         \\" + " " * 26 + "/")
    print("          \\" + "_" * 24 + "/")
    print("                   " + tint("|" + "_" * 3 + "|", SLATE))


def pan_weight(side, odd, heavy):
    total = len(side) * BASE
    if odd in side:
        total += ODD if heavy else -ODD
    return total


def parse_weigh(text):
    cleaned = text.upper()
    for mark in ("VS", "/", "=", "-", ",", ":"):
        cleaned = cleaned.replace(mark, " ")
    parts = cleaned.split()
    if len(parts) != 2:
        return "shape"
    left, right = parts
    if not left or not right:
        return "shape"
    if not all(ch in COINS for ch in left + right):
        return "unknown"
    if len(set(left + right)) != len(left) + len(right):
        return "repeat"
    if len(left) != len(right):
        return "uneven"
    return (left, right)


def parse_guess(text):
    cleaned = text.upper().replace("GUESS", " ").replace("IT", " ").strip()
    cleaned = cleaned.replace(":", " ").replace("-", " ")
    parts = cleaned.split()
    if len(parts) != 1:
        return None
    coin = parts[0]
    if len(coin) == 1 and coin in COINS:
        return coin
    return None


def parse_side(text):
    cleaned = text.upper().strip()
    for word in ("HEAVIER", "HEAVY"):
        cleaned = cleaned.replace(word, "H")
    for word in ("LIGHTER", "LIGHT"):
        cleaned = cleaned.replace(word, "L")
    cleaned = cleaned.strip()
    if cleaned == "H":
        return True
    if cleaned == "L":
        return False
    return None


def ask(prompt):
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        print("\n  The mint closes its doors. Goodbye.")
        return None


def play_round(number, odd, heavy):
    history = []
    for attempt in range(1, TRIES + 1):
        print(tint("\n  --- Round %d of %d  ---  weighing %d of %d ---"
                   % (number, ROUNDS, attempt, TRIES), SLATE))
        for line in history:
            print("   " + line)
        while True:
            raw = ask("  weigh> ")
            if raw is None:
                return None
            raw = raw.strip()
            if not raw:
                continue
            if raw.upper() in ("Q", "QUIT", "EXIT"):
                print("  Goodbye.")
                return None
            if raw.upper().startswith("GUESS") or (len(raw) == 1 and raw.upper() in COINS):
                coin = parse_guess(raw)
                if coin is None:
                    print("  Say it plainly: guess A")
                    continue
                if coin == odd:
                    print(tint("\n  The assayer clicks the false coin onto the table: %s." % coin, GREEN))
                    reply = ask("  Is it heavier or lighter? (h/l): ")
                    if reply is None:
                        return None
                    heavy_guess = parse_side(reply)
                    if heavy_guess is None:
                        print("  The scale marks it: %s is %s." % (coin, "heavy" if heavy else "light"))
                    elif heavy_guess == heavy:
                        print(tint("  Exact: %s is %s. A flawless call." % (coin, "heavy" if heavy else "light"), GREEN))
                    else:
                        print("  Right coin, wrong weight: %s is %s." % (coin, "heavy" if heavy else "light"))
                    return "found"
                print(tint("  %s rings true on the fingertip. Not the false coin." % coin, RED))
                history.append(tint("  Guessed %s, and it was sound." % coin, RED))
                break
            result = parse_weigh(raw)
            if result == "shape":
                print("  Use two pans:  AB vs CD")
                continue
            if result == "unknown":
                print("  Coins are A to H only.")
                continue
            if result == "repeat":
                print("  A coin cannot sit on both pans.")
                continue
            if result == "uneven":
                print("  Put the same number of coins on both pans.")
                continue
            left, right = result
            wl = pan_weight(left, odd, heavy)
            wr = pan_weight(right, odd, heavy)
            if wl > wr:
                verdict = tint("  LEFT pan sinks.", AMBER)
                short = "LEFT down"
            elif wr > wl:
                verdict = tint("  RIGHT pan sinks.", AMBER)
                short = "RIGHT down"
            else:
                verdict = tint("  The beam holds level.", GREEN)
                short = "level"
            balance_art(left, right)
            print(verdict)
            history.append("%-9s vs %-9s  ->  %s" % (" ".join(left), " ".join(right), short))
            break
    print(tint("\n  The mint bell rings. The false coin was %s, %s."
               % (odd, "heavy" if heavy else "light"), AMBER))
    return "miss"


def main():
    title_card()
    start = ask("\n  Press Enter to enter the assayer's room...")
    if start is None:
        return
    won = 0
    for round_no in range(1, ROUNDS + 1):
        coins = list(COINS)
        random.shuffle(coins)
        odd = coins[0]
        heavy = random.choice([True, False])
        outcome = play_round(round_no, odd, heavy)
        if outcome is None:
            return
        if outcome == "found":
            won += 1
    print(tint("\n  =======================================", SLATE))
    print("   %d of %d false coins caught. %s" % (
        won, ROUNDS,
        "The mint keeps its standard." if won == ROUNDS else "The balance keeps its secret a while longer."))
    print(tint("  =======================================\n", SLATE))


if __name__ == "__main__":
    main()
