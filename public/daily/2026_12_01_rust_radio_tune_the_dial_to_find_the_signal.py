# Daily Terminal Drop
# Date: 2026-12-01
# Title: Rust Radio: Tune the dial to find the signal

# Daily Terminal Drop
# Date: 2026-12-01
# Title: Rust Radio: Tune the dial to find the signal
import random
import os

CLEAR = "clear" if os.name == "posix" else "cls"

def clear():
    os.system(CLEAR)

def hidden_freq():
    # 0-100 in steps of 1
    return random.randint(0, 100)

def bar(freq, secret, guesses):
    # signal strength bar 0..10
    diff = abs(freq - secret)
    strength = max(0, 10 - diff // 5)
    return "#" * strength + "." * (10 - strength)

def main():
    random.seed()
    score_needed = 3
    score = 0
    rounds = 0
    max_rounds = 8
    print("\n  RUST RADIO")
    print("  Tune the dial to find the hidden signal.")
    print("  Bars show how close you are. Nail it exact to score.")
    print("  Score " + str(score_needed) + " in " + str(max_rounds) + " rounds to win.\n")
    while rounds < max_rounds and score < score_needed:
        secret = hidden_freq()
        found = False
        turns = 0
        while turns < 4 and not found:
            dial = draw_dial()
            print("  Round " + str(rounds + 1) + "/" + str(max_rounds)
                  + "  Score " + str(score) + "/" + str(score_needed))
            print("  Turn " + str(turns + 1) + "/4 in this station")
            print("  " + dial)
            try:
                pick = input("  Set dial 0-100 (q to quit): ").strip()
            except EOFError:
                return
            if pick.lower() == "q":
                print("\n  Powered down. Bye.")
                return
            if not pick.isdigit() or int(pick) > 100:
                print("  0-100 only.")
                continue
            pick = int(pick)
            turns += 1
            clear()
            if pick == secret:
                print("\n  >>> LOCKED ON! Signal found at " + str(secret) + " <<<\n")
                score += 1
                found = True
            else:
                d = abs(pick - secret)
                if d <= 2:
                    hint = "Very warm"
                elif d <= 6:
                    hint = "Warm"
                elif d <= 15:
                    hint = "Getting there"
                else:
                    hint = "Static"
                direction = "higher" if secret > pick else "lower"
                print("\n  " + hint + ". Try " + direction + ".\n")
        if not found:
            print("  Station lost. Signal was " + str(secret) + ".\n")
        rounds += 1
    clear()
    print("\n  RUST RADIO - FINAL")
    if score >= score_needed:
        print("  You fixed the radio! Score " + str(score) + "/" + str(score_needed))
    else:
        print("  Too rusty. Score " + str(score) + "/" + str(score_needed))
    print()

def draw_dial():
    # visual dial 0-100
    line = ""
    for i in range(0, 101, 5):
        if i % 25 == 0:
            line += "|"
        else:
            line += "'"
    return line

if __name__ == "__main__":
    main()
