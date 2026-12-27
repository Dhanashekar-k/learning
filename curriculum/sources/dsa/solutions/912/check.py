import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-5, 5) for _ in range(rng.randint(1, 12))],)


EDGE = [([1],), ([2, 2, 2],), ([2, 1],), ([-50000, 50000, 0],), (list(range(10, 0, -1)),), ([0] * 9 + [-1],)]


def big():
    import random
    r = random.Random(313)
    n = 5 * 10 ** 4
    return [([r.randint(-5 * 10 ** 4, 5 * 10 ** 4) for _ in range(n)],), (list(range(n)),), ([7] * n,), (list(range(n, 0, -1)),)]


run(__file__, method="sortArray", gen=gen, edge=EDGE, big=big)
