import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 5) for _ in range(rng.randint(1, 10))], rng.randint(0, 6))


def big():
    return [(list(range(10 ** 5)), -1), (list(range(10 ** 5)), 10 ** 5 - 1)]


run(__file__, method="linearSearch", gen=gen, edge=[([5], 5), ([1], 2)], big=big)
