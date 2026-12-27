import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


from collections import Counter


def is_min_heap(a):
    return all(a[i] <= a[c] for i in range(len(a)) for c in (2 * i + 1, 2 * i + 2) if c < len(a))


def is_max_heap(a):
    return all(a[i] >= a[c] for i in range(len(a)) for c in (2 * i + 1, 2 * i + 2) if c < len(a))


def valid(args, out, ref):
    nums, ind, val = args
    expect = list(nums)
    expect[ind] = val
    return is_min_heap(out) and Counter(out) == Counter(expect)


def call(sol, args):
    a = list(args[0])
    sol.heapify(a, args[1], args[2])
    return a


def gen(rng):
    a = sorted(rng.randint(0, 9) for _ in range(rng.randint(1, 10)))
    import heapq
    heapq.heapify(a)
    return (a, rng.randrange(len(a)), rng.randint(0, 9))


def big():
    a = list(range(10 ** 5))
    return [(a, 10 ** 5 - 1, -1), (a, 0, 10 ** 6)]


run(__file__, method="heapify", gen=gen, edge=[([1], 0, 5), ([1, 2, 3], 1, 2)], big=big, call=call, validate=valid)
