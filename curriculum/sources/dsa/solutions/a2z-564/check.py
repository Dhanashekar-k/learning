import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(-4, 4) for _ in range(rng.randint(1, 10))], rng.randint(-4, 4))


def big():
    import random
    r = random.Random(564)
    return [([r.randint(-10 ** 5, 10 ** 5) for _ in range(10 ** 5)], 7), ([0] * 10 ** 5, 0)]


run(__file__, method="longestSubarray", gen=gen, edge=[([10, -10, 20, 30], 5), ([0, 0, 5], 5)], big=big)
