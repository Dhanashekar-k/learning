import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    target = rng.randint(2, 20)
    n = rng.randint(1, min(6, target))
    pos = rng.sample(range(target), n)
    return (target, pos, [rng.randint(1, 5) for _ in range(n)])


EDGE = [(10, [3], [3]), (10, [0, 5], [2, 1]), (10, [6, 8], [3, 2]), (12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]),
        (10 ** 6, [0, 999999], [10 ** 6, 1]), (2, [0, 1], [1, 1])]


def big():
    import random
    r = random.Random(251)
    n = 10 ** 5
    pos = r.sample(range(10 ** 6), n)
    return [(10 ** 6, pos, [r.randint(1, 10 ** 6) for _ in range(n)]), (10 ** 6, pos, [1] * n),
            (n + 1, list(range(n)), list(range(n, 0, -1)))]


run(__file__, method="carFleet", gen=gen, edge=EDGE, big=big)
