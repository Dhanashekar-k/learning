import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 4) for _ in range(rng.randint(1, 8))], [rng.randint(1, 4) for _ in range(rng.randint(1, 8))])


def big():
    import random
    r = random.Random(1035)
    return [([r.randint(1, 20) for _ in range(500)], [r.randint(1, 20) for _ in range(500)]), ([1] * 500, [1] * 500)]


run(__file__, method="maxUncrossedLines", gen=gen, edge=[([1], [2]), ([1], [1]), ([1, 2], [2, 1])], big=big, limit=2.0)
