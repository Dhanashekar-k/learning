import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    nums = args[0]
    ret = sol.moveZeroes(nums)
    assert ret is None, "moveZeroes must return None"
    return nums


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.choice([0, 0, rng.randint(-5, 5)]) for _ in range(n)],)


EDGE = [([0],), ([1],), ([0, 0],), ([1, 2],), ([0, 0, 1],), ([-1, 0, -2],), ([2 ** 31 - 1, 0, -2 ** 31],)]


def big():
    import random
    r = random.Random(71)
    n = 10 ** 4
    return [([r.choice([0, 1, -3]) for _ in range(n)],), ([0] * n,), (list(range(1, n + 1)),), ([0] * (n // 2) + [1] * (n // 2),)]


run(__file__, method="moveZeroes", gen=gen, edge=EDGE, big=big, call=call)
