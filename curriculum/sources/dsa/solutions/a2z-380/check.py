import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 10 ** rng.randint(1, 8)),)


def big():
    return [(10 ** 18,)]


run(__file__, method="factorialNumbers", gen=gen, edge=[(1,), (6,), (23,)], big=big)
