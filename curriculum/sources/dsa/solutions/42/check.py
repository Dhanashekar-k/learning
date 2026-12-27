import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(0, 5) for _ in range(n)],)


EDGE = [([1],), ([0],), ([2, 0],), ([2, 0, 2],), ([3, 2, 1],), ([1, 2, 3],), ([5, 4, 1, 2],), ([2, 2, 2],), ([10 ** 5, 0, 10 ** 5],)]


def big():
    import random
    r = random.Random(151)
    n = 2 * 10 ** 4
    return [([r.randint(0, 10 ** 5) for _ in range(n)],), ([10 ** 5] + [0] * (n - 2) + [10 ** 5],),
            ([abs(n // 2 - i) for i in range(n)],), (list(range(n)),)]


run(__file__, method="trap", gen=gen, edge=EDGE, big=big)
