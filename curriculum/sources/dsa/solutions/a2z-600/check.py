import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    return (sorted(rng.sample(range(1, 30), rng.randint(1, 10))), rng.randint(1, 20))


def big():
    return [(list(range(1, 2001, 2)), 1000), (list(range(1, 1001)), 1000)]


run(__file__, method="findKthPositive", gen=gen, edge=[([5, 6], 3), ([1], 1), ([1, 2, 3, 4], 2)], big=big)
