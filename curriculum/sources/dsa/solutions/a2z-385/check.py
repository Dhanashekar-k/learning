import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 10 ** rng.randint(1, 9)),)


def big():
    return [(10 ** 18 - 1,)]


run(__file__, method="sumOfDigits", gen=gen, edge=[(0,), (9,), (1001,)], big=big)
