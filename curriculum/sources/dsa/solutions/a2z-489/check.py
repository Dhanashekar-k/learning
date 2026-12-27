import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    return abs(out - ref) <= 1e-6 * max(1.0, abs(ref))


def gen(rng):
    n = rng.randint(1, 7)
    return ([rng.randint(1, 30) for _ in range(n)], [rng.randint(1, 10) for _ in range(n)], rng.randint(0, 25))


def big():
    import random
    r = random.Random(489)
    n = 10 ** 5
    return [([r.randint(1, 10 ** 5) for _ in range(n)], [r.randint(1, 10 ** 5) for _ in range(n)], 10 ** 9)]


run(__file__, method="fractionalKnapsack", gen=gen, edge=[([5], [10], 0), ([10], [4], 2)], big=big, validate=valid)
