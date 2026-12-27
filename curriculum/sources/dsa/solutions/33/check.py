import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    a = sorted(rng.sample(range(-20, 21), n))
    k = rng.randint(0, n - 1)
    return (a[k:] + a[:k], rng.randint(-21, 21))


EDGE = [([1], 0), ([1], 1), ([3, 1], 1), ([3, 1], 3), ([5, 1, 3], 5), ([1, 3], 3), ([2, 3, 4, 5, 1], 1), ([-10 ** 4, 10 ** 4], 10 ** 4)]


def big():
    a = list(range(-2500, 2500))
    r = a[1234:] + a[:1234]
    return [(r, -2500), (r, 2499), (r, 10 ** 4), (a, 0)]


run(__file__, method="search", gen=gen, edge=EDGE, big=big)
