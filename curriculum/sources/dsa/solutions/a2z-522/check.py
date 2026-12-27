import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    m = [row[:] for row in args[0]]
    assert sol.shortestDistance(m) is None
    return m


def gen(rng):
    n = rng.randint(1, 5)
    return ([[0 if i == j else (rng.randint(1, 9) if rng.random() < 0.5 else -1) for j in range(n)] for i in range(n)],)


def big():
    import random
    r = random.Random(522)
    n = 100
    return [([[0 if i == j else (r.randint(1, 1000) if r.random() < 0.3 else -1) for j in range(n)] for i in range(n)],)]


run(__file__, method="shortestDistance", gen=gen, edge=[([[0]],)], big=big, call=call)
