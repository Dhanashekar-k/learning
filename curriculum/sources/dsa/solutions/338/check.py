import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 200),)


run(__file__, method="countBits", gen=gen, edge=[(0,), (1,), (8,)], big=lambda: [(10 ** 5,)])
