import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 8)
    return (rng.sample(range(0, 40), n), rng.randint(2, n))


def big():
    import random
    r = random.Random(73)
    return [(r.sample(range(10 ** 9), 10 ** 5), 5000)]


run(__file__, method="aggressiveCows", gen=gen, edge=[([1, 100], 2), ([1, 2, 3], 3)], big=big, limit=3.0)
