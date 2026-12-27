import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(0, 9) for _ in range(n)], [rng.randint(0, 1) for _ in range(n)], rng.randint(1, n))


def big():
    import random
    r = random.Random(1052)
    n = 2 * 10 ** 4
    c = [r.randint(0, 1000) for _ in range(n)]
    g = [r.randint(0, 1) for _ in range(n)]
    return [(c, g, 10 ** 4), (c, [1] * n, n), (c, g, 1)]


run(__file__, method="maxSatisfied", gen=gen, edge=[([1], [0], 1), ([5, 8], [1, 1], 2), ([3], [1], 1)], big=big)
