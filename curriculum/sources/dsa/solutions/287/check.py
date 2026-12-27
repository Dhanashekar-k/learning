import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    nums = args[0]
    before = list(nums)
    out = sol.findDuplicate(nums)
    if nums != before:
        raise AssertionError("nums was modified")
    return out


def make(rng, n, copies):
    d = rng.randint(1, n)
    others = [v for v in range(1, n + 1) if v != d]
    rng.shuffle(others)
    a = others[: n + 1 - copies] + [d] * copies
    rng.shuffle(a)
    return a


def gen(rng):
    n = rng.randint(1, 9)
    return (make(rng, n, rng.randint(2, n + 1)),)


EDGE = [([1, 1],), ([3, 3, 3, 3, 3],), ([2, 5, 9, 6, 9, 3, 8, 9, 7, 1],), ([1, 4, 4, 2, 4],), ([2, 2, 2],), ([1, 2, 3, 4, 4],)]


def big():
    import random
    r = random.Random(373)
    n = 10 ** 5
    return [(make(r, n, 2),), (make(r, n, n + 1),), (make(r, n, 1000),)]


run(__file__, method="findDuplicate", gen=gen, edge=EDGE, big=big, call=call)
