import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    a = list(args[0])
    assert sol.nextPermutation(a) is None
    return a


def gen(rng):
    return ([rng.randint(0, 3) for _ in range(rng.randint(1, 6))],)


def big():
    import random
    r = random.Random(31)
    return [([r.randint(0, 100) for _ in range(100)],), (list(range(100, 0, -1)),)]


run(__file__, method="nextPermutation", gen=gen, edge=[([7],), ([3, 2, 1],), ([1, 1, 5],)], big=big, call=call)
