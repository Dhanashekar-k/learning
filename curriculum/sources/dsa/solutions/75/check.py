import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    nums = args[0]
    assert sol.sortColors(nums) is None
    return nums


def gen(rng):
    return ([rng.randint(0, 2) for _ in range(rng.randint(1, 10))],)


EDGE = [([0],), ([2],), ([2, 2, 2],), ([1, 0],), ([2, 1, 0],), ([2, 1, 2],), ([0, 0, 1, 1, 2, 2],), ([2, 2, 0, 0],)]


def big():
    import random
    r = random.Random(73)
    return [([r.randint(0, 2) for _ in range(300)],), ([2] * 150 + [0] * 150,), ([2, 1, 0] * 100,)]


run(__file__, method="sortColors", gen=gen, edge=EDGE, big=big, call=call)
