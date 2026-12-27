import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    a = [rng.randint(0, 9) for _ in range(rng.randint(1, 10))]
    if rng.random() < 0.5:
        import heapq
        heapq.heapify(a)
    return (a,)


def big():
    return [(list(range(10 ** 5)),), (list(range(10 ** 5 - 1)) + [-1],)]


run(__file__, method="isHeap", gen=gen, edge=[([5],), ([1, 1, 1],), ([10, 20, 30, 25, 15],)], big=big)
