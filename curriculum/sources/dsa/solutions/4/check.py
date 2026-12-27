import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def close(args, out, ref):
    return isinstance(out, float) and abs(out - ref) <= 1e-9


def gen(rng):
    while True:
        a = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 6)))
        b = sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 6)))
        if a or b:
            return (a, b)


EDGE = [([], [1]), ([2], []), ([1, 1], [1, 1]), ([1, 2], [3, 4]), ([3, 4], [1, 2]), ([-10 ** 6], [10 ** 6]), ([1], [2, 3, 4, 5, 6])]


def big():
    import random
    r = random.Random(359)
    a = sorted(r.randint(-10 ** 6, 10 ** 6) for _ in range(1000))
    b = sorted(r.randint(-10 ** 6, 10 ** 6) for _ in range(1000))
    return [(a, b), (a, []), (list(range(1000)), list(range(1000, 2000)))]


run(__file__, method="findMedianSortedArrays", gen=gen, edge=EDGE, big=big, validate=close)
