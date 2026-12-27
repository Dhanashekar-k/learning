import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    ivs = []
    for _ in range(rng.randint(1, 6)):
        l = rng.randint(1, 12)
        ivs.append([l, l + rng.randint(0, 5)])
    return (ivs, [rng.randint(1, 20) for _ in range(rng.randint(1, 6))])


def big():
    import random
    r = random.Random(1851)
    n = 10 ** 5
    ivs = []
    for _ in range(n):
        l = r.randint(1, 10 ** 7 - 10 ** 5)
        ivs.append([l, l + r.randint(0, 10 ** 5)])
    return [(ivs, [r.randint(1, 10 ** 7) for _ in range(n)]), ([[1, 10 ** 7]] * n, list(range(1, n + 1)))]


run(__file__, method="minInterval", gen=gen, edge=[([[1, 1]], [1, 2]), ([[1, 10]], [5, 5])], big=big, limit=2.0)
