# Daily Terminal Drop
# Date: 2027-01-01
# Title: Copper Abacus: Four beads to make twenty-four: Cellar Counting Desk

#!/usr/bin/env python3
"""COPPER ABACUS - build twenty-four from four brass beads.

Down in the counting cellar a lamp hangs over the old copper abacus.
Four brass beads are racked on the rod and the steward's slate says ONE
number: 24. You may use each bead exactly once, in any order, with
+  -  *  /  and brackets. Every bead must land in your sum.

  (9 - 1) * (6 / 2)    a valid attempt, typed just like that
  h   ask the steward for a first step
  s   let the steward show the whole sum
  n   rack four fresh beads
  ?   show this slate again
  q   blow out the lamp

The first two hands are gentle. After that the beads may need a fraction
on the way to twenty-four. Good luck at the desk.
"""
import ast
import random
import re
from fractions import Fraction

TARGET = Fraction(24)
ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
           ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Load)


def solve(tiles, integer_only=False):
    """Return one expression using every tile to make 24, or None."""
    items = [(Fraction(n), str(n)) for n in tiles]
    return _search(items, integer_only)


def _search(items, integer_only):
    if len(items) == 1:
        return items[0][1] if items[0][0] == TARGET else None
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (av, a), (bv, b) = items[i], items[j]
            rest = [items[k] for k in range(len(items)) if k != i and k != j]
            cands = [(av + bv, "(%s + %s)" % (a, b)),
                     (av * bv, "(%s * %s)" % (a, b)),
                     (av - bv, "(%s - %s)" % (a, b)),
                     (bv - av, "(%s - %s)" % (b, a))]
            if bv != 0:
                cands.append((av / bv, "(%s / %s)" % (a, b)))
            if av != 0:
                cands.append((bv / av, "(%s / %s)" % (b, a)))
            for val, text in cands:
                if integer_only and val.denominator != 1:
                    continue
                found = _search(rest + [(val, text)], integer_only)
                if found:
                    return found
    return None


def fmt(val):
    return str(val.numerator) if val.denominator == 1 else "%d/%d" % (val.numerator, val.denominator)


def evaluate(text):
    """Read the player's sum. Raises ValueError on anything else."""
    tree = ast.parse(text, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED):
            raise ValueError("use only digits and + - * / and brackets")
        if isinstance(node, ast.Constant) and not isinstance(node.value, int):
            raise ValueError("use single digits only")
    return _eval(tree.body)


def _eval(node):
    if isinstance(node, ast.Constant):
        return Fraction(node.value)
    if isinstance(node, ast.UnaryOp):
        val = _eval(node.operand)
        return -val if isinstance(node.op, ast.USub) else val
    left, right = _eval(node.left), _eval(node.right)
    if isinstance(node.op, ast.Add):
        return left + right
    if isinstance(node.op, ast.Sub):
        return left - right
    if isinstance(node.op, ast.Mult):
        return left * right
    if right == 0:
        raise ValueError("cannot divide by zero")
    return left / right


def check(expr, tiles):
    if not re.search(r"[0-9]", expr):
        return "Type a sum, for example (6 + 4 - 2) * 4."
    if not re.fullmatch(r"[0-9+\-*/().\s]+", expr):
        return "Use only digits and + - * / and brackets."
    used = re.findall(r"\d+", expr)
    if any(len(d) > 1 for d in used):
        return "Each bead is one digit. Do not join two digits into one number."
    if sorted(int(d) for d in used) != sorted(tiles):
        return "Use every bead once: %s" % " ".join(str(t) for t in tiles)
    try:
        value = evaluate(expr.replace(" ", ""))
    except SyntaxError:
        return "The sum does not parse. Check the brackets."
    except ValueError as exc:
        return str(exc)[:1].upper() + str(exc)[1:]
    if value == TARGET:
        return None
    return "That makes %s. The slate wants 24." % fmt(value)


def first_step(solution):
    m = re.search(r"\((\d+ [-+*/] \d+)\)", solution)
    return m.group(1) if m else solution


def make_hand(good):
    while True:
        tiles = [random.randint(1, 9) for _ in range(4)]
        solution = solve(tiles)
        if not solution:
            continue
        hard = solve(tiles, integer_only=True) is None
        if good < 2 and hard:
            continue
        if good > 6 and not hard and random.random() < 0.5:
            continue
        return tiles, solution, hard


def rules():
    print()
    print("  Use all four beads once each, with + - * / and brackets.")
    print("  Example:  (6 + 4 - 2) * 4   -> 32, not 24.")
    print("  Commands:  h hint   s show answer   n new beads   ? rules   q quit")
    print()


def show(tiles, good, revealed, hint):
    print()
    print("  COPPER ABACUS   cleared: %-3d revealed: %-3d" % (good, revealed))
    print("  beads:  " + "  ".join("[ %d ]" % t for t in tiles))
    print("  target: 24")
    if hint:
        print("  hint:   start with  %s" % hint)
    print()


def main():
    print("  COPPER ABACUS - the cellar counting desk.")
    print("  Four beads, one sum, twenty-four. Type ? for the rules.")
    good = 0
    revealed = 0
    tiles, solution, hard = make_hand(good)
    hint = ""
    while True:
        show(tiles, good, revealed, hint)
        if hard and good >= 2:
            print("  (these beads may need a fraction on the way)")
        try:
            raw = input("  sum> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            print("  The lamp goes out. Good night.")
            return
        low = raw.lower()
        if not raw:
            continue
        if low in ("q", "quit", "exit"):
            print("  The lamp goes out. You cleared %d hands." % good)
            return
        if low in ("?", "help"):
            rules()
            continue
        if low in ("n", "new"):
            tiles, solution, hard = make_hand(good)
            hint = ""
            continue
        if low in ("h", "hint"):
            hint = first_step(solution)
            print("  The steward taps a pair: %s" % hint)
            continue
        if low in ("s", "show"):
            print("  The steward writes: %s = 24" % solution)
            revealed += 1
            tiles, solution, hard = make_hand(good)
            hint = ""
            continue
        problem = check(raw, tiles)
        if problem is None:
            print("  = 24. The bell rings. Well done.")
            good += 1
            tiles, solution, hard = make_hand(good)
            hint = ""
        else:
            print("  " + problem)


if __name__ == "__main__":
    main()
