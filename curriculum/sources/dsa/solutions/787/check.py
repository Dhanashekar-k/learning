import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(2, 5)
    flights = {}
    for _ in range(rng.randint(0, 9)):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            flights[(u, v)] = rng.randint(1, 20)
    src, dst = rng.sample(range(n), 2)
    return (n, [[u, v, w] for (u, v), w in flights.items()], src, dst, rng.randint(0, n - 1))


EDGE = [(2, [], 0, 1, 1), (2, [[0, 1, 5]], 0, 1, 0), (3, [[0, 1, 1], [1, 2, 1], [0, 2, 10]], 0, 2, 0), (3, [[0, 1, 1], [1, 2, 1], [0, 2, 10]], 0, 2, 1)]


def big():
    import random
    r = random.Random(787)
    n = 100
    full = [[u, v, r.randint(1, 10 ** 4)] for u in range(n) for v in range(n) if u < v]
    chain = [[i, i + 1, 1] for i in range(n - 1)] + [[0, n - 1, 10 ** 4]]
    return [(n, full, 0, 99, 99), (n, full, 0, 99, 5), (n, chain, 0, 99, 98), (n, chain, 0, 99, 97)]


run(__file__, method="findCheapestPrice", gen=gen, edge=EDGE, big=big)
