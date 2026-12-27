import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 11)
    maj = rng.randint(-5, 5)
    k = rng.randint(n // 2 + 1, n)
    rest = [rng.randint(-5, 5) for _ in range(n - k)]
    rest = [x if x != maj else maj + 1 for x in rest]
    nums = [maj] * k + rest
    rng.shuffle(nums)
    return (nums,)


EDGE = [([1],), ([-1, -1, 2],), ([2, 2, 1, 1, 1, 2, 2],), ([-10 ** 9] * 3 + [10 ** 9] * 2,), ([10 ** 9, 10 ** 9, 0],),
        ([1, 1, 2, 2, 2],), ([0, -1, 0],)]


def big():
    import random
    r = random.Random(29)
    n = 5 * 10 ** 4
    k = n // 2 + 1
    a = [-123456789] * k + [r.randint(-10 ** 9, 10 ** 9) for _ in range(n - k)]
    r.shuffle(a)
    b = [7] * k + list(range(n - k))                          # majority first, then distinct values
    return [(a,), (b,), (b[::-1],)]


run(__file__, method="majorityElement", gen=gen, edge=EDGE, big=big)
