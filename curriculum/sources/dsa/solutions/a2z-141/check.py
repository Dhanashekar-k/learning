import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 64), rng.randint(0, 64))


def big():
    return [(10 ** 9, 0), (2 ** 29 - 1, 2 ** 29)]


run(__file__, method="minBitFlips", gen=gen, edge=[(0, 0), (1, 0)], big=big)
