import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    p = rng.randint(2, 6)
    pairs = [(w, l) for w in range(1, p + 1) for l in range(1, p + 1) if w != l]
    m = rng.randint(1, min(8, len(pairs)))
    chosen = rng.sample(pairs, m)
    return ([list(x) for x in chosen],)


EDGE = [([[1, 2]],), ([[1, 2], [2, 1]],), ([[100000, 1]],), ([[3, 1], [3, 2], [1, 2]],), ([[2, 3], [1, 3], [5, 4], [6, 4]],)]


def big():
    import random
    r = random.Random(79)
    m = 10 ** 5
    seen, ms = set(), []
    while len(ms) < m:
        w, l = r.randint(1, 10 ** 5), r.randint(1, 10 ** 5)
        if w != l and (w, l) not in seen:
            seen.add((w, l)); ms.append([w, l])
    chain = [[i, i + 1] for i in range(1, m)]               # ids stay within 1..10^5
    return [(ms,), (chain,)]


run(__file__, method="findWinners", gen=gen, edge=EDGE, big=big)
