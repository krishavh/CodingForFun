# Daily Terminal Drop
# Date: 2026-12-26
# Title: Brass Die, Iron Nerve: Out-press the cellar automaton on two brass dice: Cinder Vault

#!/usr/bin/env python3
"""BRASS DIE, IRON NERVE - a push-your-luck duel in the cellar.

You play a nervous dockhand against the cellar's clockwork automaton.
Two brass dice sit on the cask. Roll them to bank embers; but a single
`1` on either die cracks the casting and you lose everything you banked
this turn. Doubles ring loud: +5 bonus embers and you may roll again.

First to 100 embers wins the night.

  r  roll the brass dice
  h  hold - bank your turn total and pass the dice
  q  quit

Your turn total resets each time the dice pass. Only a hold keeps it.
"""
import random
import sys

GOAL = 100
BUST_FACE = 1
DOUBLES_BONUS = 5
AI_HOLD_LINE = 20


def pips(v):
    rows = {
        1: ("   ", " o ", "   "),
        2: ("o  ", "   ", "  o"),
        3: ("o  ", " o ", "  o"),
        4: ("o o", "   ", "o o"),
        5: ("o o", " o ", "o o"),
        6: ("o o", "o o", "o o"),
    }
    return rows[v]


def show_dice(d1, d2):
    a, b = pips(d1), pips(d2)
    for i in range(3):
        print("      +-----+  +-----+")
        print("      | {} |  | {} |".format(a[i], b[i]))
    print("      +-----+  +-----+")


def roll_dice():
    return random.randint(1, 6), random.randint(1, 6)


def player_turn(score, ai_score):
    total = 0
    print("\n-- YOUR TURN --  you {}  |  automaton {}".format(score, ai_score))
    while True:
        cmd = input("roll (r), hold (h), quit (q) > ").strip().lower()
        if cmd in ("q", "quit"):
            print("You slip out of the cellar. Take care.")
            sys.exit(0)
        if cmd == "h":
            if total == 0:
                print("Nothing banked yet. Roll first.")
                continue
            print("You bank {} embers.".format(total))
            return total
        if cmd != "r":
            print("Use r, h or q.")
            continue
        d1, d2 = roll_dice()
        show_dice(d1, d2)
        if d1 == BUST_FACE or d2 == BUST_FACE:
            print("CLANG! A one cracks the casting. You lose {}.".format(total))
            return 0
        gained = d1 + d2
        total += gained
        print("  +{}  ->  turn total {}".format(gained, total))
        if d1 == d2:
            total += DOUBLES_BONUS
            print("  DOUBLES ring loud!  +{} bonus  ->  {}".format(DOUBLES_BONUS, total))
        if score + total >= GOAL:
            print("The scales tip past {}! Hold to claim the night.".format(GOAL))


def ai_turn(ai_score, player_score):
    total = 0
    print("\n-- AUTOMATON'S TURN --  automaton {}".format(ai_score))
    line = AI_HOLD_LINE
    if ai_score >= 70:
        line = 8
    while total < line:
        d1, d2 = roll_dice()
        show_dice(d1, d2)
        if d1 == BUST_FACE or d2 == BUST_FACE:
            print("CLANG! The automaton busts and loses {}.".format(total))
            return 0
        total += d1 + d2
        if d1 == d2:
            total += DOUBLES_BONUS
        print("  automaton turn total {}".format(total))
        if ai_score + total >= GOAL:
            print("The automaton hums, satisfied. It holds {}.".format(total))
            return total
    print("The automaton holds {}.".format(total))
    return total


def main():
    print("=" * 56)
    print("  BRASS DIE, IRON NERVE")
    print("  Push your luck against the cellar automaton.")
    print("=" * 56)
    print("Two dice. Roll for embers. A single 1 cracks the casting")
    print("and wipes your turn total. Doubles add +{}.".format(DOUBLES_BONUS))
    print("Hold to keep what you bank. First to {} embers wins.\n".format(GOAL))

    you = 0
    ai = 0
    while True:
        you += player_turn(you, ai)
        print("Scores ->  you {}   automaton {}".format(you, ai))
        if you >= GOAL:
            print("\nYou win! The cellar's lamps burn gold tonight.")
            return
        ai += ai_turn(ai, you)
        print("Scores ->  you {}   automaton {}".format(you, ai))
        if ai >= GOAL:
            print("\nThe automaton wins. The cellar goes cold.")
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nThe dice go quiet.")
