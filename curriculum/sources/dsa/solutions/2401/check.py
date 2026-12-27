import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.choice([1, 2, 4, 8, 3, 5, 6, 16]) for _ in range(rng.randint(1, 12))],)


def big():
    import random
    r = random.Random(2401)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 9) for _ in range(n)],), ([1 << (i % 30) for i in range(n)],)]


run(__file__, method="longestNiceSubarray", gen=gen, edge=[([1],), ([5, 5],), ([1, 2, 4, 8],)], big=big)
