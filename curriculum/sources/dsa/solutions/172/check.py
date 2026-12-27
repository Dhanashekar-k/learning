import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 300),)


def big():
    return [(10 ** 4,), (9999,)]


run(__file__, method="trailingZeroes", gen=gen, edge=[(0,), (25,)], big=big)
