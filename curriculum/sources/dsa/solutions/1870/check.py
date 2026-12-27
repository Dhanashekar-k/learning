import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 4)
    dist = [rng.randint(1, 9) for _ in range(n)]
    hour = round(rng.uniform(n - 1, n + 6), 2) if rng.random() < 0.8 else round(rng.uniform(0.01, n), 2)
    return (dist, max(hour, 0.01))


def big():
    import random
    r = random.Random(1870)
    n = 10 ** 5
    d = [r.randint(1, 10 ** 5) for _ in range(n)]
    return [(d, n - 1 + 0.5), (d, 10 ** 9), ([1] * (n - 1) + [10 ** 5], n - 1 + 0.01)]


EDGE = [([1, 1, 1000], 2.01), ([5], 2.5), ([1, 3, 2], 1.9), ([1, 1], 1.0)]

run(__file__, method="minSpeedOnTime", gen=gen, edge=EDGE, big=big)
