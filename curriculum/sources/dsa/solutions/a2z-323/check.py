import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 10))], rng.randint(1, 40))


def big():
    import random
    r = random.Random(323)
    return [([r.randrange(2, 10 ** 4, 2) for _ in range(200)], 9999)]


run(__file__, method="isSubsetSum", gen=gen, edge=[([1], 1), ([2, 4], 5)], big=big, limit=4.0)
