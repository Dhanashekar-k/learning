import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 10) for _ in range(rng.randint(1, 9))], rng.randint(0, 12))


EDGE = [([5], 0), ([1, 1, 1], 0), ([1, 100000], 99999), ([1, 100000], 99998), ([3, 9, 6], 2)]


def big():
    import random
    r = random.Random(1838)
    return [([r.randint(1, 10 ** 5) for _ in range(10 ** 5)], 10 ** 5), (list(range(1, 10 ** 5 + 1)), 10 ** 5), ([10 ** 5] * 10 ** 5, 0)]


run(__file__, method="maxFrequency", gen=gen, edge=EDGE, big=big)
