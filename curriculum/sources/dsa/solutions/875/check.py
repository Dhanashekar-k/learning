import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 6)
    piles = [rng.randint(1, 30) for _ in range(n)]
    return (piles, rng.randint(n, n + 40))


EDGE = [([1], 1), ([5], 1), ([5], 5), ([5], 100), ([3, 6, 7, 11], 4), ([1, 1, 1, 1], 4)]


def big():
    import random
    r = random.Random(269)
    n = 10 ** 4
    p = [r.randint(1, 10 ** 9) for _ in range(n)]
    return [(p, n), (p, 10 ** 9), ([10 ** 9] * n, n + 1)]


run(__file__, method="minEatingSpeed", gen=gen, edge=EDGE, big=big)
