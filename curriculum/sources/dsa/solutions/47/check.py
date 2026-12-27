import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 2) for _ in range(rng.randint(1, 6))],)


def big():
    return [(list(range(8)),), ([1, 1, 2, 2, 3, 3, 4, 4],)]


run(__file__, method="permuteUnique", gen=gen, edge=[([2, 2, 2],), ([0],)], big=big, norm=sorted, limit=3.0)
