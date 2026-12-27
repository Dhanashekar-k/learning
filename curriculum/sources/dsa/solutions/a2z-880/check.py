import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 6) for _ in range(rng.randint(1, 10))], rng.randint(1, 20))


def big():
    import random
    r = random.Random(880)
    return [([r.randint(1, 100) for _ in range(20)], 500)]


run(__file__, method="countSubsequenceWithTargetSum", gen=gen, edge=[([5], 3), ([1, 1, 1], 2)], big=big, limit=3.0)
