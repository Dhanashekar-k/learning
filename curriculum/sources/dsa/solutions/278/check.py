import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


_BAD = [1]


def isBadVersion(v):
    return v >= _BAD[0]


def call(sol, args):
    n, bad = args
    _BAD[0] = bad
    return sol.firstBadVersion(n)


def gen(rng):
    n = rng.randint(1, 60)
    return (n, rng.randint(1, n))


def big():
    return [(2 ** 31 - 1, 2 ** 31 - 2), (2 ** 31 - 1, 1)]


run(__file__, method="firstBadVersion", gen=gen, edge=[(1, 1), (10, 1), (10, 10)], big=big, call=call, ns={"isBadVersion": isBadVersion},
    from_loop=lambda kw: (kw["n"], kw["bad"]))
