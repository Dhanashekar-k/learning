import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(1, 6), rng.randint(1, 6)] for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(2001)
    n = 10 ** 5
    return [([[r.randint(1, 10 ** 5), r.randint(1, 10 ** 5)] for _ in range(n)],), ([[k, 2 * k] for k in range(1, n + 1)],)]


run(__file__, method="interchangeableRectangles", gen=gen, edge=[([[1, 1]],), ([[2, 4], [3, 6], [1, 3]],)], big=big)
