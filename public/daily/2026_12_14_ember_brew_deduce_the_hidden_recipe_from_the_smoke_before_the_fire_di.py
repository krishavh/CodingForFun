# Daily Terminal Drop
# Date: 2026-12-14
# Title: Ember Brew: Deduce the hidden recipe from the smoke before the fire dies

#!/usr/bin/env python3
"""Ember Brew: sniff each cauldron, deduce the hidden recipe, brew it right."""

# Daily Terminal Drop
# Date: 2026-12-14
# Title: Ember Brew: Deduce the hidden recipe from the smoke before the fire dies

import random
import sys

CLEAR = "\033[2J\033[H"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

EMBER = "\033[38;5;208m"   # hot color
SMOKE = "\033[38;5;245m"
HERB = "\033[38;5;114m"
GLASS = "\033[38;5;51m"
BAD = "\033[38;5;196m"
WIN = "\033[38;5;226m"

INGREDIENTS = [
    ("g", "ginger", "a spicy root"),
    ("m", "mint", "a cool leaf"),
    ("c", "cinnamon", "warm bark"),
    ("h", "honey", "golden syrup"),
    ("s", "sage", "a gray leaf"),
    ("b", "burnt sugar", "dark and sweet"),
]

# Feedback per slot: BURN = right herb, right slot; WARM = herb in the brew
# but wrong slot; COLD = herb not in the brew at all.
BURN, WARM, COLD = 2, 1, 0
LABEL = {BURN: "burn", WARM: "warm", COLD: "cold"}
COLOR = {BURN: EMBER, WARM: WIN, COLD: SMOKE}

ROUNDS = [(4, 5), (4, 6), (5, 6)]  # (recipe length, herb pool size)


def ask(prompt, choices):
    while True:
        try:
            raw = input(prompt).strip().lower()
        except EOFError:
            sys.exit(0)
        if raw in choices:
            return raw
        print("  try one of: " + ", ".join(sorted(choices)))


def draw_bottle(guess, results):
    """A little bottle drawing with smoke words under each slot."""
    top = "   " + " ".join(["." * 9] * len(guess))
    mid = "  (" + " ".join([f"  {g}    " for g in guess]) + ")"
    bot = "   " + " ".join(["`" * 9] * len(guess))
    row = "   " + " ".join([COLOR[r] + LABEL[r].center(9) + RESET for r in results])
    return "\n".join([top, mid, bot, row])


def score(guess, secret):
    """Slot-wise feeling, plus count hints. Classic deduction with a twist:
    a BURN slot still hides whether the rest match."""
    results = []
    secret_left = list(secret)
    for i, g in enumerate(guess):
        if secret_left and g == secret_left[i]:
            results.append(BURN)
            secret_left[i] = None
        elif g in secret_left:
            results.append(WARM)
            secret_left[secret_left.index(g)] = None
        else:
            results.append(COLD)
    return results


def play_round(length, pool, tries):
    herbs = INGREDIENTS[:pool]
    secret = [random.choice([h[0] for h in herbs]) for _ in range(length)]
    log = []
    print(f"\n{BOLD}A new recipe waits in the cauldron.{RESET}")
    print(f"{DIM}Ingredients tonight: " +
          ", ".join(f"{h[0]} = {h[1]}" for h in herbs) + RESET)
    print(f"{DIM}{length} scoops. {tries} brews before the fire dies.{RESET}")
    print(f"{DIM}Each slot whispers burn / warm / cold.{RESET}\n")

    for attempt in range(1, tries + 1):
        print(f"{BOLD}Brew {attempt} of {tries}{RESET}")
        guess = []
        for slot in range(length):
            pick = ask(f"  scoop {slot + 1}? ", {h[0] for h in herbs})
            guess.append(pick)
        results = score(guess, secret)
        log.append((attempt, list(guess), results))
        print(CLEAR)
        print(f"{BOLD}Your brews so far:{RESET}")
        for n, g, r in log:
            print(f"  brew {n}: {' '.join(g)}")
        print(draw_bottle(guess, results))
        if all(r == BURN for r in results):
            print(f"\n{WIN}{BOLD}The recipe rings true! The cauldron hums.{RESET}")
            return attempt
        print(f"{DIM}fire strength: {'#' * (tries - attempt)}{'.' * attempt}{RESET}\n")

    print(f"\n{BAD}The fire dies. The recipe was: {' '.join(secret)}{RESET}")
    return tries + 1


def main():
    print(CLEAR)
    print(f"{EMBER}{BOLD}EMBER BREW{RESET} {DIM}-- the smoke knows the recipe{RESET}")
    print(f"{DIM}Read the smoke: burn = right herb, right spot. "
          f"warm = in the brew, wrong spot. cold = not in the brew.{RESET}")
    total = 0
    plays = 0
    for level, (length, pool) in enumerate(ROUNDS, 1):
        tries = 5 + level  # the fire burns a little longer each night
        used = play_round(length, pool, tries)
        total += used
        plays += 1
        if used <= tries:
            cont = ask("\nnext cauldron? (y/n) ", {"y", "n"})
            if cont == "n":
                break
        else:
            break
    if plays and total <= sum(5 + i for i in range(plays)):
        print(f"\n{WIN}{BOLD}Master brewer! Solved in {total} brews across "
              f"{plays} night{'s' if plays > 1 else ''}.{RESET}")
    else:
        print(f"\n{DIM}You used {total} brews. The smoke teaches slowly. "
              f"Come back tomorrow.{RESET}")


if __name__ == "__main__":
    main()
