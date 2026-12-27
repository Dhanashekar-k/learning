import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-6, 6) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(493)
    n = 5 * 10 ** 4
    return [([r.randint(-2 ** 31, 2 ** 31 - 1) for _ in range(n)],), (list(range(n, 0, -1)),)]


run(__file__, method="reversePairs", gen=gen, edge=[([1],), ([-5, -5],), ([0, 0],), ([3, 1],)], big=big, limit=2.0)
