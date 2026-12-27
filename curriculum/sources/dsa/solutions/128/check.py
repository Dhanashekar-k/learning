import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(0, 12)
    return ([rng.randint(-6, 6) for _ in range(n)],)


EDGE = [([],), ([9],), ([1, 1, 1],), ([1, 2, 0, 1],), ([-1, 0, 1],), ([10 ** 9, -10 ** 9],), ([10 ** 9 - 1, 10 ** 9],),
        ([5, 4, 3, 2, 1],)]


def big():
    import random
    r = random.Random(47)
    n = 10 ** 5
    return [(list(range(n, 0, -1)),), ([r.randint(-10 ** 9, 10 ** 9) for _ in range(n)],),
            ([1] * (n // 2) + list(range(2, n // 2 + 2)),), (list(range(0, 2 * n, 2)),)]


run(__file__, method="longestConsecutive", gen=gen, edge=EDGE, big=big)
