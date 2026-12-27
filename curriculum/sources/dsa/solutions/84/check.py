import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 6) for _ in range(rng.randint(1, 10))],)


EDGE = [([1],), ([0],), ([2, 2, 2],), ([2, 0, 2],), ([10 ** 4] * 3,), ([1, 2, 3, 4, 5],), ([5, 4, 3, 2, 1],)]


def big():
    import random
    r = random.Random(353)
    n = 10 ** 5
    return [([r.randint(0, 10 ** 4) for _ in range(n)],), (list(range(n)),), (list(range(n, 0, -1)),), ([7] * n,)]


run(__file__, method="largestRectangleArea", gen=gen, edge=EDGE, big=big)
