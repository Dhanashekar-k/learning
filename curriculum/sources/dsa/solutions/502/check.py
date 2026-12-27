import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return (rng.randint(1, 6), rng.randint(0, 5), [rng.randint(0, 6) for _ in range(n)], [rng.randint(0, 12) for _ in range(n)])


def big():
    import random
    r = random.Random(502)
    n = 10 ** 5
    return [(n, 0, [r.randint(0, 10 ** 4) for _ in range(n)], [r.randint(0, 10 ** 6) for _ in range(n)]),
            (n, 10 ** 9, [r.randint(0, 10 ** 4) for _ in range(n)], [0] * n)]


run(__file__, method="findMaximizedCapital", gen=gen, edge=[(1, 0, [1], [1]), (10, 5, [1, 2], [0, 0])], big=big)
