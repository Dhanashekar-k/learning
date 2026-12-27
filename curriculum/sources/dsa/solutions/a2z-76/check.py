import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = sorted(rng.randint(0, 9) for _ in range(rng.randint(1, 6)))
    b = sorted(rng.randint(0, 9) for _ in range(rng.randint(1, 6)))
    return (a, b, rng.randint(1, len(a) + len(b)))


def big():
    import random
    r = random.Random(76)
    a = sorted(r.randint(0, 10 ** 9) for _ in range(10 ** 6))
    b = sorted(r.randint(0, 10 ** 9) for _ in range(10 ** 6))
    return [(a, b, 10 ** 6), (a, b, 2 * 10 ** 6)]


run(__file__, method="kthElement", gen=gen, edge=[([1], [2], 1), ([1, 2], [3, 4], 4)], big=big)
