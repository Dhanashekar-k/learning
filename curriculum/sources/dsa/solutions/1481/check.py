import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    arr = [rng.randint(1, 4) for _ in range(rng.randint(1, 9))]
    return (arr, rng.randint(0, len(arr)))


def big():
    import random
    r = random.Random(1481)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 9) for _ in range(n)], n // 2), ([r.randint(1, 1000) for _ in range(n)], 50000), (list(range(n)), n)]


run(__file__, method="findLeastNumOfUniqueInts", gen=gen, edge=[([1], 1), ([1, 2, 3], 0), ([1, 1, 2, 2, 3, 3], 3)], big=big)
