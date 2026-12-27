import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    nums = [rng.randint(1, 5) for _ in range(n)]
    return (rng.randint(1, sum(nums) + 3), nums)


EDGE = [(1, [1]), (2, [1]), (4, [1, 4, 4]), (15, [1, 2, 3, 4, 5]), (10 ** 9, [10 ** 4] * 3), (3, [1, 1, 1])]


def big():
    import random
    r = random.Random(97)
    n = 10 ** 5
    a = [r.randint(1, 10 ** 4) for _ in range(n)]
    return [(sum(a) // 2, a), (10 ** 9, [1] * n), (n, [1] * n), (10 ** 4, a)]


run(__file__, method="minSubArrayLen", gen=gen, edge=EDGE, big=big)
