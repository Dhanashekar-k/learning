import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 8)
    return ([rng.randint(0, 6) for _ in range(n)], [rng.randint(0, 6) for _ in range(n)], rng.randint(1, n))


def big():
    import random
    r = random.Random(2542)
    n = 10 ** 5
    a = [r.randint(0, 10 ** 5) for _ in range(n)]
    b = [r.randint(0, 10 ** 5) for _ in range(n)]
    return [(a, b, 1000), (a, b, n)]


run(__file__, method="maxScore", gen=gen, edge=[([5], [3], 1), ([5, 5], [0, 3], 1), ([10, 1, 1], [1, 10, 10], 2)], big=big)
