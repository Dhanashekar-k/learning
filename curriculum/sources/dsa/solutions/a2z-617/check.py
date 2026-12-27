import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def call(sol, args):
    return linked_vals(sol.addOne(linked(args[0])))


def gen(rng):
    n = rng.randint(1, 6)
    if rng.random() < 0.3:
        return ([9] * n,)
    d = [rng.randint(1, 9)] + [rng.choice([9, 9, rng.randint(0, 9)]) for _ in range(n - 1)]
    return (d,)


def big():
    return [([9] * 10 ** 5,), ([1] + [9] * (10 ** 5 - 1),)]


run(__file__, method="addOne", gen=gen, edge=[([0],), ([9, 9],)], big=big, call=call)
