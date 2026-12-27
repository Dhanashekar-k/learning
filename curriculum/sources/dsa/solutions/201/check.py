import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    left = rng.randint(0, 2000)
    return (left, left + rng.randint(0, 300))


run(__file__, method="rangeBitwiseAnd", gen=gen, edge=[(0, 0), (6, 6), (2 ** 31 - 1, 2 ** 31 - 1), (8, 15), (7, 8)],
    big=lambda: [(1, 2 ** 31 - 1), (2 ** 30, 2 ** 31 - 1)])
