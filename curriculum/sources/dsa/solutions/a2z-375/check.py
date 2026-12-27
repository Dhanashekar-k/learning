import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 10 ** rng.randint(1, 10)),)


def big():
    return [(10 ** 18,), (888888888888888888,)]


run(__file__, method="largestDigit", gen=gen, edge=[(0,), (100,), (9,)], big=big)
