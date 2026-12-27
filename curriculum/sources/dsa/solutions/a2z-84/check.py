import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = sorted(rng.sample(range(50), rng.randint(1, 10)))
    k = rng.randrange(len(a))
    return (a[-k:] + a[:-k] if k else a,)


def big():
    a = list(range(10 ** 5))
    return [(a[40000:] + a[:40000],)]


run(__file__, method="findKRotation", gen=gen, edge=[([9],), ([2, 3, 1],), ([1, 2, 3],)], big=big)
