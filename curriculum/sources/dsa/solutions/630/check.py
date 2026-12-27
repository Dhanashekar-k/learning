import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([[rng.randint(1, 6), rng.randint(1, 15)] for _ in range(rng.randint(1, 10))],)


def big():
    import random
    r = random.Random(630)
    n = 10 ** 4
    return [([[r.randint(1, 10 ** 4), r.randint(1, 10 ** 4)] for _ in range(n)],), ([[1, 10 ** 4] for _ in range(n)],)]


run(__file__, method="scheduleCourse", gen=gen, edge=[([[1, 2]],), ([[3, 2], [4, 3]],), ([[5, 5], [4, 6], [2, 6]],)], big=big)
