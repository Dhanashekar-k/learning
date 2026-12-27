import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return sorted(tuple(sorted(c)) for c in out)


def gen(rng):
    return ([rng.randint(1, 6) for _ in range(rng.randint(1, 10))], rng.randint(1, 12))


EDGE = [([1], 2), ([1, 1, 1, 1], 2), ([3, 3], 3), ([50], 30), ([1] * 12, 4)]


def big():
    import random
    r = random.Random(40)
    return [([r.randint(1, 50) for _ in range(100)], 30), ([1] * 100, 30), (list(range(1, 51)) * 2, 30)]


run(__file__, method="combinationSum2", gen=gen, edge=EDGE, big=big, norm=norm)
