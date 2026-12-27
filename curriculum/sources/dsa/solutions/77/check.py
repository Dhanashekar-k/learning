import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return (n, rng.randint(1, n))


def big():
    return [(20, 10)]


run(__file__, method="combine", gen=gen, edge=[(1, 1), (3, 3)], big=big, norm=sorted, limit=4.0)
