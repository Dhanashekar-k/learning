import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n, m = rng.randint(1, 5), rng.randint(1, 5)
    return ([[0] * (m - k) + [1] * k for k in (rng.randint(0, m) for _ in range(n))],)


def big():
    import random
    r = random.Random(66)
    return [([[0] * (500 - k) + [1] * k for k in (r.randint(0, 500) for _ in range(500))],)]


run(__file__, method="rowWithMax1s", gen=gen, edge=[([[0, 0], [0, 0]],), ([[0, 1], [0, 1]],)], big=big)
