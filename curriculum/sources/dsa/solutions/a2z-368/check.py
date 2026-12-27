import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 10 ** rng.randint(1, 10)),)


def big():
    return [(10 ** 18 - 1,), (13579135791357913,)]


run(__file__, method="countOddDigit", gen=gen, edge=[(0,), (7,), (2468,)], big=big)
