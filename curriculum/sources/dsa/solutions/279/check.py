import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 40),)


def big():
    return [(10 ** 4,), (9999,), (9991,)]


run(__file__, method="numSquares", gen=gen, edge=[(1,), (7,)], big=big)
