import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 8)
    return ([rng.randint(-3, 3) for _ in range(n)],)


EDGE = [([0, 0],), ([2, 3],), ([0, 4, 5],), ([-1, 1, 0, -3, 3],), ([-2, -3, 4],), ([30, -30],), ([1, 0, 0, 2],)]


def big():
    import random
    r = random.Random(127)
    n = 10 ** 5
    vals = [r.choice([-1, 1]) for _ in range(n)]       # products stay small, as the 32-bit guarantee requires
    for i in r.sample(range(n), 20):
        vals[i] = 2
    one_zero = vals[:]
    one_zero[n // 2] = 0
    return [(vals,), (one_zero,), ([0] * n,)]


run(__file__, method="productExceptSelf", gen=gen, edge=EDGE, big=big)
