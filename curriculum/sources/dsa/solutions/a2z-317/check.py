import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    arr = [rng.randint(0, 6) for _ in range(rng.randint(1, 10))]
    return (arr, rng.randint(0, sum(arr) + 2))


def big():
    import random
    r = random.Random(317)
    arr = [r.randint(0, 50) for _ in range(500)]
    return [(arr, 10)]


run(__file__, method="countPartitions", gen=gen, edge=[([0, 1], 1), ([1, 2, 3], 7)], big=big, limit=3.0)
