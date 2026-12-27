import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.choice([5, 5, 5, 10, 20]) for _ in range(rng.randint(1, 12))],)


def big():
    return [([5, 5, 10, 20] * 25000,)]


run(__file__, method="lemonadeChange", gen=gen, edge=[([10],), ([5, 10, 5, 20],)], big=big)
