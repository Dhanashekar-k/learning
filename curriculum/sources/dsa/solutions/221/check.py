import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.random()
    return ([["1" if rng.random() < p else "0" for _ in range(n)] for _ in range(m)],)


def big():
    import random
    r = random.Random(221)
    return [([["1" if r.random() < 0.9 else "0" for _ in range(300)] for _ in range(300)],), ([["1"] * 300 for _ in range(300)],)]


run(__file__, method="maximalSquare", gen=gen, edge=[([["0"]],), ([["1"]],), ([["1", "1", "1"]],)], big=big)
