import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


from collections import Counter


def is_min_heap(a):
    return all(a[i] <= a[c] for i in range(len(a)) for c in (2 * i + 1, 2 * i + 2) if c < len(a))


def is_max_heap(a):
    return all(a[i] >= a[c] for i in range(len(a)) for c in (2 * i + 1, 2 * i + 2) if c < len(a))


def valid(args, out, ref):
    return is_max_heap(out) and Counter(out) == Counter(args[0])


def call(sol, args):
    a = list(args[0])
    sol.minToMaxHeap(a)
    return a


def gen(rng):
    import heapq
    a = [rng.randint(0, 9) for _ in range(rng.randint(1, 10))]
    heapq.heapify(a)
    return (a,)


def big():
    return [(list(range(10 ** 5)),)]


run(__file__, method="minToMaxHeap", gen=gen, edge=[([1],), ([1, 2],)], big=big, call=call, validate=valid)
