import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 3000),)


def big():
    return [(10 ** 9,), (735134400,)]


run(__file__, method="divisors", gen=gen, edge=[(1,), (36,)], big=big)
