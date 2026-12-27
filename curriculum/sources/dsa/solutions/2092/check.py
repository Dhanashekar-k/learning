import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def meetings_for(rng, n, m, tmax):
    out = []
    for _ in range(m):
        x, y = rng.sample(range(n), 2)
        out.append([x, y, rng.randint(1, tmax)])
    return out


def gen(rng):
    n = rng.randint(2, 7)
    return (n, meetings_for(rng, n, rng.randint(1, 8), 4), rng.randint(1, n - 1))


def big():
    import random
    r = random.Random(2092)
    n = 10 ** 5
    chain = [[i, i + 1, 1] for i in range(n - 1)]
    return [(n, meetings_for(r, n, 10 ** 5, 1000), 1), (n, chain, 1), (n, meetings_for(r, n, 10 ** 5, 10 ** 5), 7)]


run(__file__, method="findAllPeople", gen=gen, edge=[(3, [[0, 1, 1]], 2), (4, [[1, 2, 1], [0, 1, 2]], 3)], big=big, norm=sorted, limit=2.0)
