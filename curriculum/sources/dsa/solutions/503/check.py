import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 9)
    return ([rng.randint(-3, 3) for _ in range(n)],)


EDGE = [([5],), ([3, 3, 3],), ([1, 2, 1],), ([5, 4, 3, 2, 1],), ([-10 ** 9, 10 ** 9],), ([10 ** 9, -10 ** 9, 10 ** 9],)]


def big():
    import random
    r = random.Random(239)
    n = 10 ** 4
    return [(list(range(n, 0, -1)),), ([r.randint(-10 ** 9, 10 ** 9) for _ in range(n)],), ([7] * n,), (list(range(n)),)]


run(__file__, method="nextGreaterElements", gen=gen, edge=EDGE, big=big)
