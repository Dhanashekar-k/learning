import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 10))],)


def big():
    return [(list(range(900)),)]


run(__file__, method="reverseArray", gen=gen, edge=[([7],), ([5, 5, 1],)], big=big)
