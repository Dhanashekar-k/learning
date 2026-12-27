import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    st = [rng.randint(1, 10) for _ in range(n)]
    en = [s + rng.randint(1, 5) for s in st]
    return (st, en, [rng.randint(1, 20) for _ in range(n)])


def big():
    import random
    r = random.Random(1235)
    n = 5 * 10 ** 4
    st = [r.randint(1, 10 ** 9 - 10 ** 6) for _ in range(n)]
    en = [s + r.randint(1, 10 ** 6) for s in st]
    return [(st, en, [r.randint(1, 10 ** 4) for _ in range(n)])]


run(__file__, method="jobScheduling", gen=gen, edge=[([1], [2], [7]), ([1, 2], [2, 3], [1, 1])], big=big)
