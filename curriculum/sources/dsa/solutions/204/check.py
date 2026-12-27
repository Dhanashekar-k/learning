import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.randint(0, 400),)


run(__file__, method="countPrimes", gen=gen, edge=[(0,), (1,), (2,), (3,), (4,), (5,), (9,), (10,)], big=lambda: [(5 * 10 ** 6,), (4999999,)])
