import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def ops_for(rng, nums, q):
    ops = [("NumArray", [nums])]
    n = len(nums)
    for _ in range(q):
        l = rng.randrange(n)
        r = rng.randrange(l, n)
        ops.append(("sumRange", [l, r]))
    return ops


def gen(rng):
    n = rng.randint(1, 8)
    return ops_for(rng, [rng.randint(-5, 5) for _ in range(n)], rng.randint(1, 8))


EDGE = [[("NumArray", [[7]]), ("sumRange", [0, 0])],
        [("NumArray", [[10 ** 5] * 3]), ("sumRange", [0, 2]), ("sumRange", [2, 2])],
        [("NumArray", [[1, -1]]), ("sumRange", [0, 1]), ("sumRange", [1, 1]), ("sumRange", [0, 0])]]


def big():
    import random
    r = random.Random(109)
    nums = [r.randint(-10 ** 5, 10 ** 5) for _ in range(10 ** 4)]
    ops = [("NumArray", [nums])] + [("sumRange", [0, 10 ** 4 - 1])] * 10 ** 4
    return [ops, ops_for(r, nums, 10 ** 4)]


run(__file__, cls="NumArray", design=True, gen=gen, edge=EDGE, big=big)
