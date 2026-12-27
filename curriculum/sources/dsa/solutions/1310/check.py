import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    arr = [rng.randint(0, 15) for _ in range(n)]
    qs = [sorted((rng.randrange(n), rng.randrange(n))) for _ in range(rng.randint(1, 5))]
    return (arr, qs)


def big():
    import random
    r = random.Random(1310)
    n = 3 * 10 ** 4
    arr = [r.randint(1, 10 ** 9) for _ in range(n)]
    return [(arr, [[0, n - 1]] * n), (arr, [sorted((r.randrange(n), r.randrange(n))) for _ in range(n)])]


run(__file__, method="xorQueries", gen=gen, edge=[([5], [[0, 0]]), ([1, 1], [[0, 1]])], big=big)
