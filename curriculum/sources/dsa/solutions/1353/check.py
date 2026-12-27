import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    ev = []
    for _ in range(rng.randint(1, 6)):
        s = rng.randint(1, 5)
        ev.append([s, rng.randint(s, min(6, s + 2))])
    return (ev,)


def big():
    import random
    r = random.Random(1353)
    n = 10 ** 5
    ev = []
    for _ in range(n):
        s = r.randint(1, 10 ** 5)
        ev.append([s, r.randint(s, 10 ** 5)])
    return [(ev,), ([[1, 10 ** 5]] * n,), ([[i, i] for i in range(1, n + 1)],)]


run(__file__, method="maxEvents", gen=gen, edge=[([[1, 1]],), ([[1, 1], [1, 1]],), ([[1, 5], [1, 1], [2, 2]],)], big=big)
