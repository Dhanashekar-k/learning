import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(1, 5), rng.randint(1, 5)] for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(354)
    n = 10 ** 5
    return [([[r.randint(1, 10 ** 5), r.randint(1, 10 ** 5)] for _ in range(n)],), ([[i, i] for i in range(1, n + 1)],)]


run(__file__, method="maxEnvelopes", gen=gen, edge=[([[1, 2]],), ([[1, 1], [1, 1]],), ([[2, 3], [2, 4], [3, 5]],)], big=big)
