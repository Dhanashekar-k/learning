import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    w = rng.randint(1, 6)
    return ([[rng.randint(1, w), rng.randint(1, 9)] for _ in range(rng.randint(1, 9))], w)


def big():
    import random
    r = random.Random(1105)
    return [([[1, r.randint(1, 1000)] for _ in range(1000)], 1000), ([[r.randint(1, 1000), r.randint(1, 1000)] for _ in range(1000)], 1000)]


run(__file__, method="minHeightShelves", gen=gen, edge=[([[7, 3]], 7), ([[2, 1], [2, 1]], 2)], big=big)
