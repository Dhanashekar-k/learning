import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    R, C = rng.choice([(1, 1), (1, 3), (3, 1), (3, 3), (3, 5), (5, 3)])
    return ([sorted(rng.randint(1, 9) for _ in range(C)) for _ in range(R)],)


def big():
    import random
    r = random.Random(67)
    return [([sorted(r.randint(1, 2000) for _ in range(399)) for _ in range(399)],)]


run(__file__, method="median", gen=gen, edge=[([[1], [2], [3]],), ([[1, 2, 3, 4, 5]],)], big=big)
