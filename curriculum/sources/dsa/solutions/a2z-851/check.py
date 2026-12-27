import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    arr = args[0]
    if len(out) != len(ref) or any(a >= b for a, b in zip(out, out[1:])):
        return False
    i = 0
    for x in arr:                      # out must be a subsequence of arr
        if i < len(out) and out[i] == x:
            i += 1
    return i == len(out)


def gen(rng):
    return ([rng.randint(0, 6) for _ in range(rng.randint(1, 11))],)


def big():
    import random
    r = random.Random(851)
    return [([r.randint(-10 ** 6, 10 ** 6) for _ in range(3000)],), ([5] * 3000,)]


run(__file__, method="longestIncreasingSubsequence", gen=gen, edge=[([7],), ([5, 5, 5],), ([3, 2, 1],)], big=big, validate=valid, limit=3.0)
