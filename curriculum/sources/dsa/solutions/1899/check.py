import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    trips = [[rng.randint(1, 4) for _ in range(3)] for _ in range(rng.randint(1, 8))]
    return (trips, [rng.randint(1, 4) for _ in range(3)])


def big():
    import random
    r = random.Random(1899)
    trips = [[r.randint(1, 1000) for _ in range(3)] for _ in range(10 ** 5)]
    return [(trips, [500, 500, 500]), (trips, [1000, 1000, 1000])]


run(__file__, method="mergeTriplets", gen=gen, edge=[([[1, 1, 1]], [1, 1, 1]), ([[1, 3, 1]], [1, 2, 1])], big=big)
