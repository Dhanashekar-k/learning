import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 10 ** 6),)


def big():
    return [(10 ** 18,), (10 ** 18 - 1,)]


run(__file__, method="floorSqrt", gen=gen, edge=[(1,), (4,), (99,)], big=big)
