import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = sorted(rng.randint(1, 5) for _ in range(rng.randint(1, 8)))
    k = rng.randrange(len(a))
    a = a[k:] + a[:k]
    if rng.random() < 0.4:
        rng.shuffle(a)
    return (a,)


def big():
    return [(list(range(50, 101)) + list(range(1, 50)),)]


run(__file__, method="check", gen=gen, edge=[([1, 1, 1],), ([2, 1],), ([1],)], big=big)
