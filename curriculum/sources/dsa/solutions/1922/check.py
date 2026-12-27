import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(1, 4),)


run(__file__, method="countGoodNumbers", gen=gen, n=300, edge=[(1,), (2,), (5,)], big=lambda: [(10 ** 15,), (10 ** 15 - 1,), (50,)])
