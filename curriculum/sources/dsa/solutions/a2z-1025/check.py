import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    nums = [rng.randint(0, 31) for _ in range(rng.randint(1, 8))]
    qs = [[rng.randint(0, 31), rng.randint(0, 31)] for _ in range(rng.randint(1, 6))]
    return (nums, qs)


def big():
    import random
    r = random.Random(1707)
    return [([r.randint(0, 10 ** 9) for _ in range(10 ** 5)], [[r.randint(0, 10 ** 9), r.randint(0, 10 ** 9)] for _ in range(10 ** 5)])]


run(__file__, method="maximizeXor", gen=gen, edge=[([1], [[1, 0]]), ([7], [[0, 7]])], big=big, limit=6.0)
