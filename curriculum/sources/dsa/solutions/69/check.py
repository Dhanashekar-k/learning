import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([rng.randint(0, 100), rng.randint(0, 10 ** 6)]),)


def big():
    return [(2 ** 31 - 1,), (2147395600,)]


run(__file__, method="mySqrt", gen=gen, edge=[(0,), (1,), (2147395599,)], big=big)
