import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    # exactly one valid index pair, as LeetCode guarantees
    while True:
        n = rng.randint(2, 9)
        a = sorted(rng.randint(-6, 6) for _ in range(n))
        i, j = sorted(rng.sample(range(n), 2))
        t = a[i] + a[j]
        if sum(1 for x in range(n) for y in range(x + 1, n) if a[x] + a[y] == t) == 1:
            return (a, t)


EDGE = [([2, 7, 11, 15], 9), ([-1, 0], -1), ([0, 0, 3, 4], 0), ([1, 2, 3, 4, 4, 9, 56, 90], 8), ([-1000, 1000], 0), ([5, 25, 75], 100)]


def big():
    n = 3 * 10 ** 4
    a = [-1000] * (n - 2) + [999, 1000]               # the only pair is the last two
    b = [-1000, -999] + [1000] * (n - 2)              # the only pair is the first two
    return [(a, 1999), (b, -1999)]


run(__file__, method="twoSum", gen=gen, edge=EDGE, big=big)
