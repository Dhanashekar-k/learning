import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(1, n) for _ in range(n)], [rng.randint(1, 20) for _ in range(n)])


def big():
    import random
    r = random.Random(547)
    n = 10 ** 5
    return [([r.randint(1, n) for _ in range(n)], [r.randint(1, 500) for _ in range(n)])]


run(__file__, method="jobSequencing", gen=gen, edge=[([1], [5]), ([1, 1, 1], [3, 2, 1])], big=big)
