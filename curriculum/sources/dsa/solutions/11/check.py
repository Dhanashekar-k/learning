import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 10)
    return ([rng.randint(0, 6) for _ in range(n)],)


EDGE = [([1, 1],), ([0, 0],), ([0, 10000],), ([10000, 10000],), ([1, 2, 1],), ([4, 3, 2, 1, 4],), ([1, 8, 100, 2, 100, 4, 8, 3, 7],)]


def big():
    import random
    r = random.Random(67)
    n = 10 ** 5
    return [([r.randint(0, 10 ** 4) for _ in range(n)],), (list(range(n)),), ([10 ** 4] * n,),
            ([min(i, n - 1 - i) for i in range(n)],)]


run(__file__, method="maxArea", gen=gen, edge=EDGE, big=big)
