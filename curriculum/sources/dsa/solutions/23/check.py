import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.mergeKLists([linked(x) for x in args[0]]))


def gen(rng):
    return ([sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 5))],)


EDGE = [([],), ([[]],), ([[], []],), ([[1]],), ([[1, 1], [1, 1]],)]


def big():
    import random
    r = random.Random(23)
    many = [[r.randint(-10 ** 4, 10 ** 4)] for _ in range(10 ** 4)]
    few = [sorted(r.randint(-10 ** 4, 10 ** 4) for _ in range(5000)) for _ in range(2)]
    mid = [sorted(r.randint(-10 ** 4, 10 ** 4) for _ in range(10)) for _ in range(1000)]
    return [(many,), (few,), (mid,)]


run(__file__, method="mergeKLists", gen=gen, edge=EDGE, big=big, call=call)
