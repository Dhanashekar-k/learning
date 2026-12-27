import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 4) for _ in range(rng.randint(1, 14))],)


def big():
    import random
    r = random.Random(2799)
    return [([r.randint(1, 50) for _ in range(1000)],), ([7] * 1000,), (list(range(1, 1001)),)]


run(__file__, method="countCompleteSubarrays", gen=gen, edge=[([1],), ([1, 2],), ([5, 5, 5, 5],)], big=big)
