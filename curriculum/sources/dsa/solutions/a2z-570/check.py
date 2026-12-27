import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


from collections import Counter


def is_min_heap(a):
    return all(a[i] <= a[c] for i in range(len(a)) for c in (2 * i + 1, 2 * i + 2) if c < len(a))


def is_max_heap(a):
    return all(a[i] >= a[c] for i in range(len(a)) for c in (2 * i + 1, 2 * i + 2) if c < len(a))


def valid(args, out, ref):
    return is_min_heap(out) and Counter(out) == Counter(args[0])


def call(sol, args):
    a = list(args[0])
    sol.buildMinHeap(a)
    return a


def gen(rng):
    return ([rng.randint(0, 9) for _ in range(rng.randint(1, 10))],)


def big():
    return [(list(range(10 ** 5, 0, -1)),)]


run(__file__, method="buildMinHeap", gen=gen, edge=[([1],), ([9, 8, 7, 6],)], big=big, call=call, validate=valid)
