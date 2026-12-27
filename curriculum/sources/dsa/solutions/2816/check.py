import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.doubleIt(linked(args[0])))


def gen(rng):
    n = rng.randint(1, 8)
    d = [rng.choice([rng.randint(0, 9), 9, 4, 5]) for _ in range(n)]
    if n > 1 and d[0] == 0:
        d[0] = rng.randint(1, 9)
    return (d,)


EDGE = [([0],), ([5],), ([9, 9, 9],), ([4, 9],), ([1, 0, 0],)]


def big():
    import random
    r = random.Random(2816)
    return [([9] * 10 ** 4,), ([r.randint(1, 9)] + [r.randint(0, 9) for _ in range(10 ** 4 - 1)],), ([4] * 10 ** 4,)]


run(__file__, method="doubleIt", gen=gen, edge=EDGE, big=big, call=call)
