import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(1, 10), rng.randint(1, 5)] for _ in range(rng.randint(1, 9))],)


def big():
    import random
    r = random.Random(1834)
    n = 10 ** 5
    return [([[r.randint(1, 10 ** 9), r.randint(1, 10 ** 9)] for _ in range(n)],), ([[1, r.randint(1, 10)] for _ in range(n)],)]


run(__file__, method="getOrder", gen=gen, edge=[([[1, 1]],), ([[5, 2], [1, 3]],), ([[1, 2], [1, 2]],)], big=big)
