import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 5)
    pairs = {(a, b) for a in range(1, n + 1) for b in range(1, n + 1) if a != b}
    trust = [list(p) for p in rng.sample(sorted(pairs), rng.randint(0, len(pairs)))]
    if n > 1 and rng.random() < 0.4:
        j = rng.randint(1, n)
        trust = [t for t in trust if t[0] != j] + [[p, j] for p in range(1, n + 1) if p != j and [p, j] not in trust]
    return (n, trust)


def big():
    n = 1000
    trust = [[p, 7] for p in range(1, n + 1) if p != 7] + [[p, p % n + 1] for p in range(1, n + 1) if p != 7 and p % n + 1 != 7]
    return [(n, trust)]


run(__file__, method="findJudge", gen=gen, edge=[(1, []), (2, [])], big=big)
