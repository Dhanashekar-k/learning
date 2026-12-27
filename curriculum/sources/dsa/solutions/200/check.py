import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    m, n = rng.randint(1, 6), rng.randint(1, 6)
    p = rng.random()
    return ([["1" if rng.random() < p else "0" for _ in range(n)] for _ in range(m)],)


EDGE = [([["0"]],), ([["1"]],), ([["1", "0", "1"], ["0", "1", "0"], ["1", "0", "1"]],), ([["1"] * 6 for _ in range(6)],)]


def big():
    import random
    r = random.Random(200)
    rnd = [["1" if r.random() < 0.5 else "0" for _ in range(300)] for _ in range(300)]
    full = [["1"] * 300 for _ in range(300)]
    checker = [["1" if (i + j) % 2 == 0 else "0" for j in range(300)] for i in range(300)]
    return [(rnd,), (full,), (checker,)]


run(__file__, method="numIslands", gen=gen, edge=EDGE, big=big)
