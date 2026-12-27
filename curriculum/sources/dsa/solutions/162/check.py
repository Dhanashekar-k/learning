import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def valid(args, out, ref):
    a = args[0]
    n = len(a)
    left = a[out - 1] if out > 0 else float("-inf")
    right = a[out + 1] if out < n - 1 else float("-inf")
    return 0 <= out < n and a[out] > left and a[out] > right


def gen(rng):
    n = rng.randint(1, 10)
    a = [rng.randint(0, 9)]
    while len(a) < n:
        x = rng.randint(0, 9)
        if x != a[-1]:
            a.append(x)
    return (a,)


def big():
    return [(list(range(1000)),), (list(range(1000, 0, -1)),)]


run(__file__, method="findPeakElement", gen=gen, edge=[([5],), ([3, 2, 1],), ([1, 2, 3],)], big=big, validate=valid)
