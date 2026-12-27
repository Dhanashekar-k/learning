import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def mutate(rng, g):
    i = rng.randrange(8)
    return g[:i] + rng.choice("AC".replace(g[i], "") or "A") + g[i + 1:]


def gen(rng):
    start = "".join(rng.choice("AC") for _ in range(8))
    bank, g = [], start
    for _ in range(rng.randint(0, 6)):
        g = mutate(rng, g)
        bank.append(g)
    for _ in range(rng.randint(0, 4)):
        bank.append("".join(rng.choice("AC") for _ in range(8)))
    bank = list(dict.fromkeys(bank))[:10]
    end = rng.choice(bank) if bank and rng.random() < 0.8 else mutate(rng, start)
    if end == start:
        end = mutate(rng, start)
    return (start, end, bank)


def big():
    return [("AAAAAAAA", "CCCCCCCC", ["CAAAAAAA", "CCAAAAAA", "CCCAAAAA", "CCCCAAAA", "CCCCCAAA", "CCCCCCAA", "CCCCCCCA", "CCCCCCCC"])]


run(__file__, method="minMutation", gen=gen, edge=[("AACCGGTT", "AACCGGTA", [])], big=big)
