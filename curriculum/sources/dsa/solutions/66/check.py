import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    d = [rng.choice([9, 9, rng.randint(0, 9)]) for _ in range(n)]
    if n > 1 and d[0] == 0:
        d[0] = rng.randint(1, 9)
    return (d,)


EDGE = [([0],), ([9],), ([9, 9, 9],), ([1, 9, 9],), ([8, 9],), ([1, 0, 0],), ([9] * 100,)]


def big():
    return [([9] * 100,), ([1] + [0] * 99,), ([1] + [9] * 99,)]


run(__file__, method="plusOne", gen=gen, edge=EDGE, big=big)
