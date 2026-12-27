import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (sorted(rng.randint(0, 6) for _ in range(rng.randint(1, 8))), sorted(rng.randint(0, 6) for _ in range(rng.randint(1, 8))))


def big():
    import random
    r = random.Random(45)
    return [(sorted(r.randint(0, 10 ** 5) for _ in range(10 ** 5)), sorted(r.randint(0, 10 ** 5) for _ in range(10 ** 5)))]


run(__file__, method="intersection", gen=gen, edge=[([1, 2], [3, 4]), ([1, 1, 1], [1, 1])], big=big)
