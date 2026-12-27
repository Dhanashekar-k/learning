import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(rng.randint(1, 10))], rng.randint(1, 30))


def big():
    import random
    r = random.Random(879)
    return [([r.randint(50, 100) for _ in range(20)], 999)]


run(__file__, method="checkSubsequenceSum", gen=gen, edge=[([7], 7), ([4, 3, 9, 2], 10)], big=big, limit=3.0)
