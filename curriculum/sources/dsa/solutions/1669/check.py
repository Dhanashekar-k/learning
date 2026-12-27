import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    l1, a, b, l2 = args
    return linked_vals(sol.mergeInBetween(linked(l1), a, b, linked(l2)))


def gen(rng):
    n = rng.randint(3, 9)
    a = rng.randint(1, n - 2)
    b = rng.randint(a, n - 2)
    return ([rng.randint(0, 9) for _ in range(n)], a, b, [rng.randint(10, 19) for _ in range(rng.randint(1, 4))])


def big():
    import random
    r = random.Random(1669)
    n = 10 ** 4
    return [(list(range(n)), 1, n - 2, list(range(n))), (list(range(n)), 5000, 5000, [7] * n)]


EDGE = [([0, 1, 2], 1, 1, [9]), ([5, 6, 7], 1, 1, [8, 9, 10])]

run(__file__, method="mergeInBetween", gen=gen, edge=EDGE, big=big, call=call)
