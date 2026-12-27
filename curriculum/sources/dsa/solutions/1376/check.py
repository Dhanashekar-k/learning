import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def company(rng, n, chain=False):
    order = list(range(n))
    rng.shuffle(order)
    head = order[0]
    manager = [-1] * n
    for k in range(1, n):
        manager[order[k]] = order[k - 1] if chain else order[rng.randrange(k)]
    has_sub = set(m for m in manager if m != -1)
    inform = [rng.randint(1, 1000) if e in has_sub else 0 for e in range(n)]
    return (n, head, manager, inform)


def gen(rng):
    return company(rng, rng.randint(1, 10), chain=rng.random() < 0.2)


def big():
    import random
    r = random.Random(1376)
    return [company(r, 10 ** 5), company(r, 10 ** 5, chain=True)]


run(__file__, method="numOfMinutes", gen=gen, edge=[(1, 0, [-1], [0]), (3, 1, [1, -1, 1], [0, 5, 0])], big=big)
