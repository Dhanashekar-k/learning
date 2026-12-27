import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def with_dominant(rng, n, vmax):
    d = rng.randint(1, vmax)
    k = n // 2 + 1 + rng.randint(0, n - n // 2 - 1)
    others = []
    while len(others) < n - k:
        v = rng.randint(1, vmax + 1)
        if v != d:
            others.append(v)
    arr = [d] * k + others
    rng.shuffle(arr)
    return (arr,)


def gen(rng):
    return with_dominant(rng, rng.randint(1, 10), 3)


def big():
    import random
    r = random.Random(2780)
    n = 10 ** 5
    tail = [7] * (n // 2 - 1) + [9] * (n // 2 + 1)        # dominant 9 only in the right part
    return [with_dominant(r, n, 10 ** 9), (tail,)]


run(__file__, method="minimumIndex", gen=gen, edge=[([1],), ([1, 1],), ([1, 1, 2],)], big=big)
