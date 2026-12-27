import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    p = rng.random()
    return ([1 if rng.random() < p else 0 for _ in range(n)],)


EDGE = [([1],), ([0],), ([1, 1],), ([0, 0],), ([1, 0],), ([0, 1, 0],), ([1, 1, 1, 1],), ([1, 0, 1, 0, 1],)]


def big():
    import random
    r = random.Random(3)
    n = 10 ** 5
    return [([1] * n,), ([0] * n,), ([r.randint(0, 1) for _ in range(n)],), ([1 if i % 1000 else 0 for i in range(n)],)]


run(__file__, method="longestSubarray", gen=gen, edge=EDGE, big=big)
