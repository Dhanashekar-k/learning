import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 6) for _ in range(rng.randint(1, 11))],)


def big():
    import random
    r = random.Random(633)
    n = 1000
    return [([r.randint(1, 10 ** 6) for _ in range(n)],), (list(range(1, 501)) + list(range(500, 0, -1)),)]


run(__file__, method="longestBitonicSequence", gen=gen, edge=[([7],), ([5, 5, 5],), ([3, 2, 1],)], big=big)
