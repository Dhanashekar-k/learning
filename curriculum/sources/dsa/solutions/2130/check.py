import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return sol.pairSum(linked(args[0]))


def gen(rng):
    return ([rng.randint(1, 9) for _ in range(2 * rng.randint(1, 5))],)


EDGE = [([1, 1],), ([1, 100000],), ([9, 1, 1, 9],), ([1, 9, 9, 1],)]


def big():
    import random
    r = random.Random(2130)
    return [([r.randint(1, 10 ** 5) for _ in range(10 ** 5)],), ([10 ** 5] * 10 ** 5,)]


run(__file__, method="pairSum", gen=gen, edge=EDGE, big=big, call=call)
