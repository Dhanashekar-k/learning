import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 3000),)


def big():
    return [(10 ** 6,)]


run(__file__, method="countPrimes", gen=gen, edge=[(1,), (2,)], big=big)
