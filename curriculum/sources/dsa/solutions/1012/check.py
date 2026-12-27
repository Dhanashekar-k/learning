import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 5000),)


def big():
    return [(10 ** 9,), (987654321,)]


run(__file__, method="numDupDigitsAtMostN", gen=gen, edge=[(1,), (11,), (1000,)], big=big)
