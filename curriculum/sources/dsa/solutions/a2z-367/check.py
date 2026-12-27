import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([0, rng.randint(0, 99), rng.randint(0, 10 ** rng.randint(1, 18))]),)


def big():
    return [(10 ** 18,), (10 ** 18 - 1,)]


run(__file__, method="countDigits", gen=gen, edge=[(0,), (9,), (10,), (1000,)], big=big)
