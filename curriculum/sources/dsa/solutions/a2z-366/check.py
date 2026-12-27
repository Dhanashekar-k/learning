import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (rng.choice([rng.randint(1, 10 ** 8), rng.choice([1, 2, 9, 153, 370, 371, 407, 1634, 8208, 9474, 54748])]),)


def big():
    return [(10 ** 8,), (99999999,)]


run(__file__, method="isArmstrong", gen=gen, edge=[(1,), (9474,)], big=big)
