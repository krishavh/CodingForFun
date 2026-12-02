# Daily Terminal Drop
# Date: 2026-12-02
# Title: Bubble Tea Truck: Serve the orders before the queue boils over

# Daily Terminal Drop
# Date: 2026-12-02
# Title: Bubble Tea Truck
# Subtitle: Serve the orders before the queue boils over

import os
import random
import time

CLEAR = "clear" if os.name == "posix" else "cls"

TOPPINGS = ["boba", "mango", "lychee", "taro", "matcha"]


def clear():
    os.system(CLEAR)


def new_order():
    size = random.choice(["S", "M", "L"])
    picks = random.sample(TOPPINGS, random.randint(1, 3))
    patience = {"S": 9, "M": 7, "L": 5}[size]
    return {"size": size, "items": picks, "patience": patience}


def order_text(o):
    return "%s  [%s]  %s/5" % (o["size"], " ".join(o["items"]), o["patience"])


def draw(queue, score, misses, msg):
    clear()
    print("  BUBBLE TEA TRUCK")
    print("  Serve each order: size letter + topping words.")
    print("  Example: m boba matcha   (or: small boba matcha)")
    print("  Patience drops each second. Empty glass or 0 patience = miss.")
    print()
    print("  QUEUE (next customer first)")
    for i, o in enumerate(queue):
        print("  %d. %s" % (i + 1, order_text(o)))
    if not queue:
        print("  (empty - next order soon)")
    print()
    print("  Score: %d   Misses: %d/5" % (score, misses))
    if msg:
        print()
        print("  %s" % msg)
    print()
    print("  Your cup: %s" % " ".join(CUP))


CUP = []


def read_order(raw):
    words = raw.lower().split()
    sizes = {"s": "S", "m": "M", "l": "L",
             "small": "S", "medium": "M", "large": "L"}
    if not words or words[0] not in sizes:
        return None
    size = sizes[words[0]]
    items = []
    for w in words[1:]:
        if w in TOPPINGS:
            if w not in items:
                items.append(w)
        else:
            return None
    return {"size": size, "items": items}


def main():
    global CUP
    random.seed()
    score = 0
    misses = 0
    queue = []
    msg = ""
    next_spawn = time.time() + 2
    last_tick = time.time()
    start = time.time()

    print("  BUBBLE TEA TRUCK")
    print("  Serve: size letter or word, then toppings.")
    print("  Press Enter to start.")
    try:
        input()
    except EOFError:
        pass

    while misses < 5 and time.time() - start < 180:
        now = time.time()
        if now - last_tick >= 1:
            last_tick = now
            for o in queue:
                o["patience"] -= 1
            expired = [o for o in queue if o["patience"] <= 0]
            for o in expired:
                queue.remove(o)
                misses += 1
                msg = "Too slow! %s order walked away." % o["size"]
            if now >= next_spawn and len(queue) < 5:
                queue.append(new_order())
                next_spawn = now + random.randint(4, 8)
            draw(queue, score, misses, msg)
            msg = ""

        raw = ""
        # non-blocking-ish: check once per loop with tiny sleep
        import select
        import sys
        r, _, _ = select.select([sys.stdin], [], [], 0.1)
        if r:
            line = sys.stdin.readline()
            if not line:
                break
            raw = line.strip()
            if raw in ("q", "quit", "exit"):
                break
            order = read_order(raw)
            CUP = []
            if order is None:
                msg = "Bad ticket! Use: size + toppings (m boba taro)"
            elif queue and order["size"] == queue[0]["size"] \
                    and sorted(order["items"]) == sorted(queue[0]["items"]):
                served = queue.pop(0)
                score += {"S": 10, "M": 15, "L": 20}[served["size"]]
                bonus = 5 if served["patience"] >= 5 else 0
                score += bonus
                msg = "Served! +%d%s" % (
                    {"S": 10, "M": 15, "L": 20}[served["size"]],
                    " +5 fast!" if bonus else "")
                next_spawn = min(next_spawn, time.time() + 2)
            elif queue:
                wrong = queue[0]
                wrong["patience"] -= 2
                msg = "Wrong cup! %s customer is upset (-2 patience)" % wrong["size"]
            else:
                msg = "Nobody in line! Slow down."
            draw(queue, score, misses, msg)
            msg = ""
        else:
            time.sleep(0.05)

    clear()
    print("  BUBBLE TEA TRUCK - CLOSED")
    print("  Score: %d" % score)
    print("  Misses: %d" % misses)
    mins = int((time.time() - start) / 60)
    print("  Shift lasted: %d min" % mins)
    if score >= 100:
        print("  Best barista on the block!")
    elif score >= 50:
        print("  Solid shift!")
    else:
        print("  Tough crowd.")
    print()


if __name__ == "__main__":
    main()
