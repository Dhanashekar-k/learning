import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 12)
    return ([rng.randint(-3, 3) for _ in range(n)],)


EDGE = [([1],), ([7, 7, 7],), ([1, 2],), ([-1000, 1000],), ([-1000, -1000, 1000],), ([0, 0, 1, 1, 1, 2],)]


def big():
    import random
    r = random.Random(5)
    distinct = list(range(-1000, -1000 + 44))          # counts 1..44 sum to 990: all unique
    arr = [v for i, v in enumerate(distinct) for _ in range(i + 1)] + [999] * 10
    r.shuffle(arr)
    return [(arr,), ([r.randint(-1000, 1000) for _ in range(1000)],)]


run(__file__, method="uniqueOccurrences", gen=gen, edge=EDGE, big=big)
