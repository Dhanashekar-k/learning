import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def close(args, out, ref):
    return abs(out - ref) <= 1e-5


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(-6, 6) for _ in range(n)], rng.randint(1, n))


EDGE = [([5], 1), ([-1], 1), ([-10 ** 4] * 4, 2), ([10 ** 4, -10 ** 4], 2), ([1, 2, 3], 3), ([0, 0, 0, 9], 1)]


def big():
    import random
    r = random.Random(83)
    n = 10 ** 5
    a = [r.randint(-10 ** 4, 10 ** 4) for _ in range(n)]
    return [(a, 1), (a, n // 2), (a, n), ([-10 ** 4] * n, 3)]


run(__file__, method="findMaxAverage", gen=gen, edge=EDGE, big=big, validate=close)
