import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    n = rng.randint(1, 10)
    a = sorted(rng.sample(range(-20, 21), n))
    k = rng.randint(0, n - 1)
    return (a[k:] + a[:k],)


EDGE = [([1],), ([2, 1],), ([1, 2],), ([11, 13, 15, 17],), ([5, 1, 2, 3, 4],), ([2, 3, 4, 5, 1],), ([5000, -5000],)]


def big():
    a = list(range(-2500, 2500))
    return [(a[1:] + a[:1],), (a,), (a[2500:] + a[:2500],)]


run(__file__, method="findMin", gen=gen, edge=EDGE, big=big)
