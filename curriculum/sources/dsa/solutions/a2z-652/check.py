import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return ([rng.randint(1, 500) for _ in range(rng.randint(1, 8))],)


def big():
    import random
    r = random.Random(652)
    return [([r.randint(1, 10 ** 5) for _ in range(10 ** 5)],)]


run(__file__, method="primeFactors", gen=gen, edge=[([1],), ([97],)], big=big)
