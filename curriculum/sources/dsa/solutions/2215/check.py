import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def norm(out):
    return [sorted(out[0]), sorted(out[1])]


def gen(rng):
    a = [rng.randint(-4, 4) for _ in range(rng.randint(1, 8))]
    b = [rng.randint(-4, 4) for _ in range(rng.randint(1, 8))]
    return (a, b)


EDGE = [([1], [1]), ([1], [2]), ([5, 5, 5], [6]), ([-1000, 1000], [1000]), ([1, 2, 3, 3], [1, 1, 2, 2]), ([0], [0, 0, 0])]


def big():
    import random
    r = random.Random(181)
    return [([r.randint(-1000, 1000) for _ in range(1000)], [r.randint(-1000, 1000) for _ in range(1000)]),
            (list(range(-1000, 0)), list(range(0, 1000))), ([7] * 1000, [7] * 1000)]


run(__file__, method="findDifference", gen=gen, edge=EDGE, big=big, norm=norm)
