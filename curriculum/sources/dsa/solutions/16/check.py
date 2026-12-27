import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from itertools import combinations
from harness import *


def valid(args, out, ref):
    # random inputs can have two sums equally close (one above, one below); any achievable closest sum is right
    nums, target = args
    sums = {sum(c) for c in combinations(nums, 3)} if len(nums) <= 12 else {out}
    return out in sums and abs(out - target) == abs(ref - target)


def gen(rng):
    n = rng.randint(3, 8)
    return ([rng.randint(-6, 6) for _ in range(n)], rng.randint(-20, 20))


EDGE = [([0, 0, 0], 1), ([1, 1, 1], 3), ([1, 1, 1, 0], -100), ([-1000, 1000, 0], 10 ** 4), ([1000, 1000, 1000, -1000], -10 ** 4)]


def big():
    import random
    r = random.Random(311)
    a = [r.randint(-1000, 1000) for _ in range(500)]
    return [(a, 10 ** 4), (a, -10 ** 4), (list(range(0, 1500, 3)), 2)]


run(__file__, method="threeSumClosest", gen=gen, edge=EDGE, big=big, validate=valid, limit=3.0)
