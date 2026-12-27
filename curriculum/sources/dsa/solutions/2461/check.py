import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    return ([rng.randint(1, 5) for _ in range(n)], rng.randint(1, n))


EDGE = [([5], 1), ([4, 4, 4], 3), ([1, 2, 3], 3), ([1, 1, 2], 2), ([9, 9, 1, 2], 2), ([10 ** 5, 1, 10 ** 5], 2), ([2, 2], 1)]


def big():
    import random
    r = random.Random(197)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 5) for _ in range(n)], 300), (list(range(1, n + 1)), n), ([7] * n, 2),
            ([(i % 1000) + 1 for i in range(n)], 1000)]


run(__file__, method="maximumSubarraySum", gen=gen, edge=EDGE, big=big)
