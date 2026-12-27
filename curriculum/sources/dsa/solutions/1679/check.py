import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(1, 6) for _ in range(n)], rng.randint(1, 10))


EDGE = [([5], 10), ([5, 5], 10), ([1, 1, 1], 2), ([2, 2, 2, 2], 4), ([10 ** 9, 1], 10 ** 9 + 1), ([10 ** 9, 10 ** 9], 10 ** 9)]


def big():
    import random
    r = random.Random(193)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 9) for _ in range(n)], 10 ** 9), ([r.randint(1, 100) for _ in range(n)], 101),
            ([3] * n, 6), (list(range(1, n + 1)), n + 1)]


run(__file__, method="maxOperations", gen=gen, edge=EDGE, big=big)
