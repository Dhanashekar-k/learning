import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 10)
    return ([rng.choice([-1, 1]) * rng.randint(1, 4) for _ in range(n)],)


EDGE = [([8, -8],), ([-2, -1, 1, 2],), ([1, 2, 3, -10],), ([10, 2, -5],), ([-1000, 1000],), ([1000, -1000],),
        ([1, -1, 1, -1],), ([5, 5, -5],), ([-5, -5],), ([3, 3],)]


def big():
    import random
    r = random.Random(7)
    n = 10 ** 4
    return [([i % 999 + 1 for i in range(n - 1)] + [-1000],),          # one left-mover clears everything
            ([r.choice([-1, 1]) * r.randint(1, 1000) for _ in range(n)],),
            ([1, -1] * (n // 2),)]


run(__file__, method="asteroidCollision", gen=gen, edge=EDGE, big=big)
