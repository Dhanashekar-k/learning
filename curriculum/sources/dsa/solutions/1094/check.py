import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    t = rng.randint(1, 5)
    trips = []
    for _ in range(t):
        a = rng.randint(0, 6)
        b = rng.randint(a + 1, 7)
        trips.append([rng.randint(1, 4), a, b])
    return (trips, rng.randint(1, 8))


EDGE = [([[1, 0, 1000]], 1), ([[2, 0, 1000]], 1), ([[2, 1, 5], [3, 5, 7]], 3), ([[100, 999, 1000]], 100),
        ([[3, 2, 7], [3, 7, 9], [8, 3, 9]], 11), ([[1, 0, 1]] * 3, 3)]


def big():
    import random
    r = random.Random(139)
    trips = []
    for _ in range(1000):
        a = r.randint(0, 999)
        trips.append([r.randint(1, 100), a, r.randint(a + 1, 1000)])
    return [(trips, 10 ** 5), (trips, 1000), ([[100, 0, 1000]] * 1000, 10 ** 5)]


run(__file__, method="carPooling", gen=gen, edge=EDGE, big=big)
